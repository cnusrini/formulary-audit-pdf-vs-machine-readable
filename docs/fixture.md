# Fixture protocol

The correctness fixture in version 0.4.0 (development) is a 39-unit invented example. It tests software behavior;
it is not a payer dataset, prevalence sample, or upstream producer validation.
CI checks all five field labels, primary outcomes, and matched flags against
independently specified expectations.

The additional 150 selected producer records in `data/payer_samples/` are loaded
into separate analysis tables. Their supplied values and labels can be checked
for internal agreement, but they are not independent hand verification and do
not replace the planned research fixture described below.

The planned research fixture is 20 matches and 20 mismatches per payer, 120
total. It does not exist yet. Report any shortfall; never manufacture records.

1. Freeze source versions, payer years, plan sets, tier maps, and rule options.
2. Record a fixed selection seed and candidate pools from the full export.
   Cover observed outcomes, tiers, brands/generics, and applicable policies.
3. A verifier inspects PDF pages, JSON plan records, and applicable policies
   without consulting producer values. Record raw values and evidence.
4. A second verifier checks records independently and resolves disagreements.
5. Establish expected unit and field outcomes using written rules independently
   of the implementation. Record keys, primary outcome, matched, and all fields.
6. Check the hand-labeled input tables against these labels. Separately check
   the producer export for the same unit keys against those labels.
7. Record sources, rights, selection, reviewers, quotas, shortfalls, and limits
   in `data/DATASHEET.md` before releasing real data.

Producer agreement measures outcome agreement, not all extraction accuracy.
Errors that leave compared outcomes unchanged may remain undetected. Headline
payer percentages come from the full export, never the balanced fixture.
