# Data handling

The AI Loss E2 source CSV is not distributed with this repository. The expected input is 463 source records and 81 fields, from which the observable-screening pipeline loads only 20 allowlisted analytical fields. An authorized analyst may place a permitted local copy at data/external/data.csv. The repository's ignore rules and Docker build context exclude this file.

The described source is the E2 material in the [AI Loss research repository](https://github.com/Ethical-Intelligence-Lab/ai_loss), including its [E2 analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R). The locally analyzed file's expected SHA-256 is 41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf; exact upstream correspondence is unverified.

Before analysis, compare the file fingerprint against the manifest being used and confirm that the protocol and cohort profile match the frozen configuration. The expected fingerprint for the locally supplied file used in the reported analysis is documented in the aggregate evidence metadata. Its exact correspondence to an upstream release has not been verified.

The analysis materializes only the 20 allowlisted analytical columns. Identifiers, contact and response IDs, respondent timestamps, free text, and all other source columns are excluded. Pairing is maintained within source records. Raw data and participant-level intermediate results remain local; only disclosure-reviewed aggregates are included in evidence.

The manifest template is descriptive metadata. It does not establish data rights, consent compatibility, privacy basis, or institutional ethics approval.
