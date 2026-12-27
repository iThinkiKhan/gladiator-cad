# 2026-12-27 — Codex competition robotics review

Read the A21 index and README, existing agent context, firmware Link v2/Sensor Core/Interface v1, bench recorder and SensorJson.cpp. The archived architecture still describes C6; current hardware plan uses the Orange Pi Zero 2W, so Pi implementation status needs independent verification. No CAD/power/firmware changes.

Durable proposal: `docs/COMPETITION_ROBOTICS_REVIEW.md`. Offline power and health CSV exporter and tests added under firmware/tools and firmware/tests. Six synthetic tests pass. Not run on live hardware or imported into AdvantageScope GUI. Keep this as a review workstream; do not promote or interrupt A21. No projectile or actuator interface.
