# RC27 — Source readback reconciliation and legal-date review candidate

## Frozen baseline
RC23 `8d2d4b91b80a95d1517f4f5a2008663410d5b513` preserved. RC24 `edc54ab9a2ba7cea1a64e61bdb90b44839e0e647`, RC25 `6dfb162aa5ba7553d655e1953f4230b28bfcddce`, RC26 `ecc4e1919ec848c81e6868b98dada8c8ece74d73` already existed and were reused, rather than recreating RC24. Main `b90b4e78f3e6cd66f5e78d508ad590a15e569eb0` must remain unchanged.

## Fresh primary original archive acquisition and readback
On December 2, 2026 at UTC 15:16, the existing GitHub artifact ID 14475213513 from run 44408980803 was successfully downloaded as a 23,556,527-byte ZIP. Container independently computed SHA-256 `553be37c5b5931b1c0e6ff92c652d102c5527772aadf4a4dac32e429fccf95cf`, matching frozen RC24/RC26 records. All fourteen acquired member original bytes independently rehashed exactly to source_manifest.json, including signed Ley39 PDF `167bb21cc824ffcff256713cc4f3c640baa381b29c8f55c0074dbdd1df811f00`, DOC `fb414ae1a184c81902d58d285c61034f24f378cd0900df9241ba8ed18904a7ae`, and CEE-AC-26-110 `a07cd66e5e3cdf471902faa07489c0e2329f7be2b7126046bf601aecd95ab962`. ZIP CRC integrity passed. Count closure 15 requested = 14 acquired + 1 failed OGP Civil Code, with no unlisted member. These bytes are source manifestations, not certified authenticity or legal conclusions.

The source archive is still in temporary session storage and retained as GitHub Actions artifact until 2027-02-16. No independently authorized persistent off-device archive or restore test has been performed. This cannot pass a release preservation gate. The new RC27 GitHub workflow performs *another* read-only acquisition by exact run/artifact name and validates all extracted original bytes against the pinned manifest; that CI result requires exact-head verification.

## Legal clause and date contradiction
The recovered signed Ley 39 PDF was rendered directly from its hash-verified bytes. On physical PDF page 51 (printed 51), Section 69 says the law begins thirty days after approval. Physical page 1 contains the handwritten original approval date March 10, 2026. Excluding approval day yields April 9, 2026 as a computed candidate. SUTRA's official laws index lists April 8, 2026. These remain independent source assertions; an index entry does not supersede signed operative wording, but legal counting conventions and authoritative interpretation require qualified review. No effective-date certification is claimed.

## Prior software and integration receipts
RC24/RC26 already executed full Centinelas and Spiderweb pinned exporter CLIs with synthetic fixtures; TheHub accepted the Spiderweb package and a Centinelas no-location fixture, but **rejected Centinelas municipality-only location** because its schema demands latitude/longitude. RC26 tested a synthetic in-memory schema candidate allowing nongeometric municipality-only location without fabricating centroid coordinates. No source repository/schema was modified and no approved compatibility migration took effect. MoneySweep source_monitor production integration remains blocked. Actual operational cross-repository rollback has not been tested.

## Current remaining material gates
- OSIPE original eRE/eJAVAA testing report/annex, requested implementation schedule, exact tested build version, deployment receipts, independent cybersecurity/acceptance evidence
- Signed, operational 2028 JAVAA regulation and complete CEE 2028 electoral calendar with all amendments and complete denominators
- Authoritative legal interpretation of Ley 39 effectiveness April 8 vs April 9
- Approved, versioned Centinelas/Hub admin-only location contract, full pinned production integration, real loss/recovery testing
- Permanent source archive with verified independent off-device restore, privacy/legal/security/evidence independent QA, explicit release authorization

## Release
Audit only. No source authority assumptions from hashes, no original files committed to Git, no live CEE monitoring, no production/main/other-repository writes, no voter data, no autonomous public allegations, no source denominator inference from indexed absence.
