import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { calculateScenario } from '../src/index.mjs';
import {
  assertOutputReplaceable,
  buildOutputLibraryMetadata,
  calculateSharePointScenario,
} from '../src/sharepoint-adapter.mjs';

const fixture = JSON.parse(await readFile(new URL('../fixtures/activity-cost-scenario.synthetic.json', import.meta.url), 'utf8'));

function listRows() {
  return {
    project: { ProjectCode: 'SYN-PROJECT-01', ProjectRevision: 4 },
    scenario: {
      ProjectKey: 'SYN-PROJECT-01',
      ScenarioId: fixture.scenarioId,
      InputRevision: 2,
      CalculationContractVersion: fixture.contractVersion,
      Period: fixture.period,
      EvaluatedAt: fixture.evaluatedAt,
      CurrencyCode: fixture.currencyCode,
      RateSensitivityBps: fixture.rateSensitivityBps,
    },
    activities: fixture.activities.map((row) => ({
      ScenarioId: fixture.scenarioId,
      ActivityId: row.activityId,
      Quantity: row.quantity,
      QuantityUnit: row.quantityUnit,
      RateUnit: row.rateUnit,
      UnitRateMinorUnits: row.unitRateMinorUnits,
      SourceRevision: 3,
    })),
  };
}

test('SharePoint List rows calculate byte-equivalent results through the existing core', () => {
  const rows = listRows();
  const expected = calculateScenario(fixture);
  const result = calculateSharePointScenario({ ...rows, aggregateProvider: fixture.aggregateProvider });
  assert.deepEqual(result.result, expected);
  assert.equal(result.projectKey, 'SYN-PROJECT-01');
  assert.deepEqual(result.sourceRecordIds, [
    'project:SYN-PROJECT-01@4',
    `scenario:${fixture.scenarioId}@2`,
    `activity:${fixture.scenarioId}:ACT-001@3`,
    `activity:${fixture.scenarioId}:ACT-002@3`,
  ]);
});

test('SharePoint List row order does not change calculation output or source identities', () => {
  const rows = listRows();
  const original = calculateSharePointScenario(rows);
  rows.activities.reverse();
  const reversed = calculateSharePointScenario(rows);
  assert.deepEqual(reversed.result, original.result);
  assert.deepEqual(reversed.sourceRecordIds, original.sourceRecordIds);
});

test('adapter rejects broken project and scenario relationships, duplicate IDs, and excess precision', () => {
  const wrongProject = listRows();
  wrongProject.scenario.ProjectKey = 'OTHER-PROJECT';
  assert.throws(() => calculateSharePointScenario(wrongProject), /ProjectKey/);

  const wrongScenario = listRows();
  wrongScenario.activities[0].ScenarioId = 'OTHER-SCENARIO';
  assert.throws(() => calculateSharePointScenario(wrongScenario), /different Scenario/);

  const duplicate = listRows();
  duplicate.activities.push(structuredClone(duplicate.activities[0]));
  assert.throws(() => calculateSharePointScenario(duplicate), /Duplicate ActivityId/);

  const excessPrecision = listRows();
  excessPrecision.activities[0].Quantity = 1.23456;
  assert.throws(() => calculateSharePointScenario(excessPrecision), /decimal places/);
});

test('output library metadata binds record revisions and forbids replacing edited or issued outputs', () => {
  const calculated = calculateSharePointScenario(listRows());
  const metadata = buildOutputLibraryMetadata({
    calculated,
    templateVersion: 'manual-template-1',
    outputRevision: 1,
    outputContentHash: 'a'.repeat(64),
  });
  assert.equal(metadata.HumanEdited, false);
  assert.equal(metadata.OutputContentHash, 'a'.repeat(64));
  assert.equal(metadata.InputRevision, 2);
  assert.doesNotThrow(() => assertOutputReplaceable(metadata));
  assert.throws(() => assertOutputReplaceable({ ...metadata, HumanEdited: true }), { code: 'OUTPUT_IMMUTABLE' });
  assert.throws(() => assertOutputReplaceable({ ...metadata, IssuedAt: '2026-10-25T00:00:00Z' }), { code: 'OUTPUT_IMMUTABLE' });
});

test('SharePoint mapping retains source relationships, precision, history, and cutover gates', async () => {
  const mapping = JSON.parse(await readFile(
    new URL('../../../contracts/sharepoint-project-scenario.mapping.json', import.meta.url), 'utf8'));
  assert.equal(mapping.status, 'source-design-only-fictional-core-parity-verified-legacy-position-budget-parity-open');
  const positionLines = mapping.lists.find((list) => list.name === 'CareOps Costing Position Budget Lines');
  assert.deepEqual(positionLines.relationships.map((relation) => [relation.source, relation.required]), [
    ['nsw_Project', false],
    ['nsw_CostCentre', true],
    ['nsw_BudgetSubmission', true],
  ]);
  const fte = positionLines.columns.find((column) => column.name === 'FTE');
  const budget = positionLines.columns.find((column) => column.name === 'TotalCost');
  assert.equal(fte.decimalPlaces, 4);
  assert.equal(budget.decimalPlaces, 2);
  assert.equal(mapping.identity_and_security.source_owner_fields.includes('OwningTeam'), true);
  assert.equal(mapping.identity_and_security.common_provenance_columns.length, 7);
  assert.equal(mapping.output_library.write_policy.includes('never overwrite'), true);
  assert.ok(mapping.cutover_gates.length >= 3);
});
