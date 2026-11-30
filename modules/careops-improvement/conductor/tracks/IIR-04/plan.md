# Local implementation and acceptance

- [x] Specify portfolio measures, reporting outputs and treatment of unknown outcomes.
- [x] Implement local projections and report generation; the module's 34 local tests pass across source, platform and packaging checks.
- [ ] Review measure definitions, interpretation and reporting use with governance and service owners.
- [ ] Qualify native refresh, access, rendering and query behavior for the selected analytics platform.
- [ ] Keep any operational use or performance determination separately authorized.

Generated local reports and tests do not establish native refresh/rendering or validate clinical, governance or performance conclusions. See the module README and [analytics acceptance scope](../../../../platform/analytics/README.md).

Local sprint verification: Both runs generated identical semantic model, Overview, Scorecard, RDL, printable HTML and event-log contents.

Pilot design decision: present the first period as a descriptive baseline. Review denominators and unknowns before adopting targets or issuing ratings.
