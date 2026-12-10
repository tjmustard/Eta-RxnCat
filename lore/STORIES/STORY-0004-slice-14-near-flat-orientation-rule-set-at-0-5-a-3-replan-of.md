**Planned.** Slice 14's near-flat orientation rule was held open for TJ's threshold. The mission's execution order assumed the threshold would be set without changing the search.

**Forced the replan.** TJ ruled 12-09 "A: absolute 0.5 Å³ (Rec)". The rule: |V| < 0.5 Å³ (strict) at any declared orientation centre excludes a member as `orientation_ambiguous`, tested before the sign comparison. A seed inside eps fails `seed:orientation_ambiguous`. A member exactly at eps is not ambiguous. Many members inside eps is recorded as a finding and is never tuned away. The CPA SI seeds measure 2.29 to 2.78 Å³.

**What changed.** Slice 14's Mini-requirement 3 hold was lifted, with tests at 0.25, 0, 1.0 and a flat seed, plus mutations. ADR-0100 (PROPOSED) records the rule. Slice 06 now records |V| for every member and centre in the CPA and NHC reruns, with the count inside eps per pathway in the proof. NHC's table stays local only. Source: ccbe2a4.
