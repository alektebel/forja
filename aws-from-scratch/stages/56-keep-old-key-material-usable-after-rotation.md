# Stage 56: Keep old key material usable after rotation

**Edit:** `kms.py` → `MasterKey.rotate`

## Context

Rotation keeps older key material available for decryption.

## Your task

Keep old key material usable after rotation.

## Predict

> Can ciphertext from before rotation still be decrypted afterward?

## Check

```bash
forja test aws-from-scratch --stage 56
```

Next: `forja stage aws-from-scratch 57`
