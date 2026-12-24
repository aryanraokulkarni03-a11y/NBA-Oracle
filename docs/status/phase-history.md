# NBA Oracle phase history

The original progress notes below describe the April 2026 build. Hosted-service references are historical. See the [offline replay](../../README.md) for the current walkthrough.

Phase 1 is complete locally:
- frozen snapshot validation
- deterministic replay engine
- `BET`, `LEAN`, and `SKIP` decision flow
- calibration, source-quality, and market-discipline reporting
- test coverage for the validation core

Phase 2 is complete:
- real live-provider wiring for schedule, odds, stats, and injuries
- live-slate assembly path with no-slate-day handling
- dual local-plus-Supabase storage path in code
- bundle and `--live` execution modes through the Phase 1 predictor
- Phase 2.2 schedule fallback derives the upcoming slate from odds when the official live scoreboard is stale
- real live verification has produced non-zero snapshots and predictions with no `supabase_error:...`

Phase 3 is complete for the current system scope and now operating in evidence-accumulation mode:
- baseline-backed stability review command
- automatic baseline refresh on incompatible replay/config/model metadata
- ROI, CLV, and calibration-aware drift assessment
- timing/freshness review with event logs
- evidence-backed market-readiness locks for moneylines vs totals/props
- analyst-containment checks, disagreement logging, and model-review bookkeeping
- official outcome-grading command that backfills finished winners into stored live predictions

Phase 4A is complete:
- FastAPI operating-core app and protected route layer
- auth bootstrap command plus token-based operator access
- scheduler/meta-scheduler run path
- Telegram and Gmail delivery services
- explicit project-local runtime bootstrap path
- learning-review execution path
- runtime job, notification, and learning-review persistence

Phase 4B is complete:
- React/Vite dashboard scaffold
- authenticated top-nav operator shell
- overview, today, performance, stability, learning, providers, and operations pages
- inline operator action panels backed by real Phase 4A routes
- production build path through `dashboard/`
- hosted frontend path on `Vercel`

Phase 4C is complete for the chosen deployment shape:
- startup sanity command
- CORS + hosted API base support for `Vercel + Cloudflare Tunnel`
- runtime truth now includes startup checks and notification history
- deployment and recovery runbooks
- Cloudflare Tunnel deployment path and Vercel SPA rewrite config
- dashboard-wide refresh after operator actions
- hosted verification through `Vercel + Cloudflare Tunnel + Supabase`

Phase 5 is complete for the current scope:
- human-readable reason translation
- bookmaker/provider naming cleanup
- inline metric explanations
- in-product guide page and operator-confidence copy pass
- page-level interpretation guidance on Today and Providers
- advanced-only raw technical detail exposure on prediction cards

Phase 6 is complete for the current operating scope:
- single hosted-mode launcher
- recurring scheduler automation helpers
- simpler daily operator workflow
- tunnel/runtime reliability polish
- evidence-loop reliability hardening for postgame grading
- final one-shot execution order for the full ops closeout
- Phase 6 runbook and helper scripts now exist for launcher and scheduler setup
- free-first local dashboard workflow is now the recommended daily path

Phase 7A is complete for the current scope:
- actionable Today workflow with completed games removed from the main pregame surface
- next-up slate visibility for later stored prediction dates
- predicted-vs-actual performance truth inside the existing Performance page
- accuracy summary blocks for overall, BET, and LEAN graded calls

Phase 7B is complete for the current scope:
- market-aware prior blending for probability formation
- richer injury impact and team-strength features
- timing-aware and uncertainty-aware bet gating
- segmented moneyline evaluation and learning features
- report-visible market prior, timing, uncertainty, and segment fields

## Plans and runbooks

- Full master spec: [docs/spec/master-spec.md](../spec/master-spec.md)
- Project status matrix: [docs/status/project-status-matrix.md](../status/project-status-matrix.md)
- Changes matrix: [docs/status/changes-matrix.md](../status/changes-matrix.md)
- Project audit: [docs/status/project-audit.md](../status/project-audit.md)
- Phase 1 implementation plan: [docs/plans/implementation/phase-1.md](../plans/implementation/phase-1.md)
- Phase 2 implementation plan: [docs/plans/implementation/phase-2.md](../plans/implementation/phase-2.md)
- Phase 2.1 hardening pass: [docs/plans/implementation/phase-2-1.md](../plans/implementation/phase-2-1.md)
- Phase 3 implementation plan: [docs/plans/implementation/phase-3.md](../plans/implementation/phase-3.md)
- Phase 3 runbook: [docs/runbooks/phase-3.md](../runbooks/phase-3.md)
- Phase 3.1 hardening plan: [docs/plans/implementation/phase-3-1.md](../plans/implementation/phase-3-1.md)
- Phase 4 restructure: [docs/plans/implementation/phase-4.md](../plans/implementation/phase-4.md)
- Phase 4A operating core plan: [docs/plans/implementation/phase-4a.md](../plans/implementation/phase-4a.md)
- Phase 4A runbook: [docs/runbooks/phase-4a.md](../runbooks/phase-4a.md)
- Phase 4B dashboard plan: [docs/plans/implementation/phase-4b.md](../plans/implementation/phase-4b.md)
- Phase 4B runbook: [docs/runbooks/phase-4b.md](../runbooks/phase-4b.md)
- Phase 4C integration plan: [docs/plans/implementation/phase-4c.md](../plans/implementation/phase-4c.md)
- Phase 5 clarity plan: [docs/plans/implementation/phase-5.md](../plans/implementation/phase-5.md)
- Phase 6 operations plan: [docs/plans/implementation/phase-6.md](../plans/implementation/phase-6.md)
- Phase 6 runbook: [docs/runbooks/phase-6.md](../runbooks/phase-6.md)
- Phase 7 split note: [docs/plans/implementation/phase-7.md](../plans/implementation/phase-7.md)
- Phase 7A forecast-visibility plan: [docs/plans/implementation/phase-7a.md](../plans/implementation/phase-7a.md)
- Phase 7B intelligence plan: [docs/plans/implementation/phase-7b.md](../plans/implementation/phase-7b.md)
- Deployment runbook: [docs/runbooks/deployment.md](../runbooks/deployment.md)
- Recovery runbook: [docs/runbooks/recovery.md](../runbooks/recovery.md)
- Phase 4 closeout runbook: [docs/runbooks/phase-4.md](../runbooks/phase-4.md)
- Supabase Phase 4A schema: [supabase/phase4a_schema.sql](../../supabase/phase4a_schema.sql)
- Supabase Phase 3 schema: [supabase/phase3_schema.sql](../../supabase/phase3_schema.sql)
- Phase 3 outcome-grading schema: [supabase/phase3_2_schema.sql](../../supabase/phase3_2_schema.sql)
- Phase 1 runbook: [docs/runbooks/phase-1.md](../runbooks/phase-1.md)
- Phase 2 runbook: [docs/runbooks/phase-2.md](../runbooks/phase-2.md)
- Supabase Phase 2 schema: [supabase/phase2_schema.sql](../../supabase/phase2_schema.sql)
- Problems tracker: [docs/plans/problems-plan.md](../plans/problems-plan.md)
- FTW solutions plan: [docs/plans/ftw-plan.md](../plans/ftw-plan.md)
- Research report: [docs/research/prediction-systems-and-public-sentiment-signals.md](../research/prediction-systems-and-public-sentiment-signals.md)
