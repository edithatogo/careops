import { calculateScenario } from './index.mjs';

const MAX_QUANTITY_SCALE = 4;

function requiredText(value, field) {
  if (typeof value !== 'string' || value.trim().length === 0) {
    throw new TypeError(`${field} must be non-empty text.`);
  }
  return value;
}

function quantityValue(value, activityId) {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < 0) {
    throw new TypeError(`Quantity for ${activityId} must be a non-negative number.`);
  }
  const scaled = value * (10 ** MAX_QUANTITY_SCALE);
  if (!Number.isSafeInteger(Math.round(scaled)) || Math.abs(scaled - Math.round(scaled)) > 1e-7) {
    throw new TypeError(`Quantity for ${activityId} exceeds ${MAX_QUANTITY_SCALE} decimal places.`);
  }
  return value;
}

/** Adapt SharePoint List row values into the existing costing-core contract. */
export function calculateSharePointScenario({ project, scenario, activities, aggregateProvider }) {
  if (!Array.isArray(activities) || activities.length === 0) {
    throw new TypeError('At least one Scenario Activity List row is required.');
  }
  const projectKey = requiredText(project?.ProjectCode, 'ProjectCode');
  const projectRevision = project?.ProjectRevision;
  if (!Number.isSafeInteger(projectRevision) || projectRevision < 1) {
    throw new TypeError('ProjectRevision must be a positive integer.');
  }
  const scenarioId = requiredText(scenario?.ScenarioId, 'ScenarioId');
  if (scenario?.ProjectKey !== projectKey) {
    throw new TypeError('Scenario ProjectKey must match the selected Project List row.');
  }
  const scenarioRevision = scenario?.InputRevision;
  if (!Number.isSafeInteger(scenarioRevision) || scenarioRevision < 1) {
    throw new TypeError('InputRevision must be a positive integer.');
  }

  const seen = new Set();
  const activityRevisions = new Map();
  const coreActivities = activities.map((row) => {
    const activityId = requiredText(row?.ActivityId, 'ActivityId');
    if (row?.ScenarioId !== scenarioId) {
      throw new TypeError(`Activity ${activityId} belongs to a different Scenario List row.`);
    }
    if (seen.has(activityId)) throw new TypeError(`Duplicate ActivityId ${activityId}.`);
    seen.add(activityId);
    if (!Number.isSafeInteger(row?.SourceRevision) || row.SourceRevision < 1) {
      throw new TypeError(`SourceRevision for ${activityId} must be a positive integer.`);
    }
    activityRevisions.set(activityId, row.SourceRevision);
    const quantityUnit = requiredText(row?.QuantityUnit, 'QuantityUnit');
    return {
      activityId,
      quantity: quantityValue(row?.Quantity, activityId),
      quantityUnit,
      rateUnit: requiredText(row?.RateUnit, 'RateUnit'),
      unitRateMinorUnits: row?.UnitRateMinorUnits,
    };
  });

  const input = {
    contractVersion: scenario?.CalculationContractVersion,
    scenarioId,
    period: scenario?.Period,
    evaluatedAt: scenario?.EvaluatedAt,
    currencyCode: scenario?.CurrencyCode,
    rateSensitivityBps: scenario?.RateSensitivityBps,
    activities: coreActivities,
    ...(aggregateProvider === undefined ? {} : { aggregateProvider }),
  };
  const result = calculateScenario(input);
  return {
    projectKey,
    scenarioId,
    inputRevision: scenarioRevision,
    sourceRecordIds: [
      `project:${projectKey}@${projectRevision}`,
      `scenario:${scenarioId}@${scenarioRevision}`,
      ...[...seen].sort().map((id) => `activity:${scenarioId}:${id}@${activityRevisions.get(id)}`),
    ],
    result,
  };
}

/** Build library columns for a new output revision without overwriting a prior file. */
export function buildOutputLibraryMetadata({
  calculated,
  templateVersion,
  outputRevision,
  outputContentHash,
  generationMode = 'manual-template',
}) {
  if (!calculated || !calculated.result || !Array.isArray(calculated.sourceRecordIds)) {
    throw new TypeError('A calculated SharePoint scenario result is required.');
  }
  requiredText(templateVersion, 'TemplateVersion');
  if (!Number.isSafeInteger(outputRevision) || outputRevision < 1) {
    throw new TypeError('OutputRevision must be a positive integer.');
  }
  if (typeof outputContentHash !== 'string' || !/^[a-f0-9]{64}$/.test(outputContentHash)) {
    throw new TypeError('OutputContentHash must be the lowercase SHA-256 of the actual output bytes.');
  }
  if (!['manual-template', 'structured-generation'].includes(generationMode)) {
    throw new TypeError('GenerationMode is not supported.');
  }
  return {
    ProjectKey: calculated.projectKey,
    ScenarioId: calculated.scenarioId,
    SourceRecordIds: [...calculated.sourceRecordIds].sort(),
    InputRevision: calculated.inputRevision,
    CalculationContractVersion: calculated.result.contractVersion,
    TemplateVersion: templateVersion,
    OutputRevision: outputRevision,
    OutputContentHash: outputContentHash,
    GenerationMode: generationMode,
    HumanEdited: false,
    IssuedAt: null,
  };
}

/** Refuse in-place regeneration when the existing artifact has human edits or is issued. */
export function assertOutputReplaceable(existing) {
  if (existing?.HumanEdited === true || existing?.IssuedAt != null) {
    const error = new Error('Human-edited or issued outputs require a new library file/revision.');
    error.code = 'OUTPUT_IMMUTABLE';
    throw error;
  }
}
