# Optional AWS demonstration infrastructure

This Terraform configuration describes an isolated VPC, public subnet and route, a restricted security group, and one Ubuntu 24.04 x86 EC2 instance running the complete Docker Compose stack. It has not been applied. Local startup never invokes Terraform or needs AWS credentials.

The default candidate is `t3.large` (2 vCPU, 8 GiB) with a 50-GiB encrypted gp3 root volume. This is a demonstration sizing assumption, not a measured concurrency/latency guarantee. Model downloads need outbound Internet access and may take several minutes. All database/model/session volumes live on this instance; there is no managed backup, redundancy, TLS endpoint or production identity verification.

The AMI comes from Canonical's public SSM parameter `/aws/service/canonical/ubuntu/server/noble/stable/current/amd64/hvm/ebs-gp3/ami-id`. See [Canonical's Ubuntu AMI guidance](https://documentation.ubuntu.com/aws/aws-how-to/instances/build-cloudformation-templates/). IMDSv2 is required, storage is encrypted, and only reviewer-CIDR browser/SSH ingress is opened. Other backend/database/model ports remain on the private Docker network.

## Prepare and inspect

Prerequisites: Terraform 1.6 or later, AWS credentials supplied outside source control, permission to create the listed networking/compute resources and read the public SSM parameter, and a public copy of this repository with `scripts/start.sh` at its root. Use a release tag for repeatability. `repo_url` deliberately rejects credential-bearing URLs and shell characters. If the submission uses a different default branch, set `repo_ref` explicitly.

Run from this directory:

```bash
terraform init
terraform fmt -check
terraform validate
terraform plan \
  -var='repo_url=https://github.com/YOUR-ACCOUNT/kisanvaani-YOUR-NAME.git' \
  -var='repo_ref=main' \
  -var='allowed_cidr=YOUR-PUBLIC-IP/32' \
  -var='key_name=YOUR-EXISTING-EC2-KEYPAIR'
```

Replace the placeholders before planning. Default `allowed_cidr=127.0.0.1/32` intentionally permits no useful remote access; `0.0.0.0/0` is rejected. SSH is usable only if you supply an existing EC2 key-pair name; its private key stays on your machine. A key-pair name is not a private key. This is a restricted demonstration of synthetic records, not an Internet service for real farmers.

No `terraform apply` has been run or authorized. Inspect the plan and cost before any separately approved provisioning. Cloud-init installs Docker/Compose from Ubuntu packages, clones the selected public branch/tag and starts a systemd unit invoking `bash scripts/start.sh`. That script generates the runtime `.env` on the machine. No model keys, database passwords, session secrets or private keys are Terraform inputs or outputs. Optional API credentials, if later chosen, must be supplied directly to the host's protected `.env`, never user-data, Terraform variables or state.

After separately approved provisioning, outputs give the demonstration URL and instance ID. Watch `/var/log/cloud-init-output.log`, `systemctl status kisanvaani`, and `docker compose logs -f initialize` over authorized SSH. First-run model download failures appear in initialization logs; an EC2 `running` state is not proof that the product/models are ready. An optional SSH tunnel can forward local port 8080 to instance-local port 8080. HTTP is for restricted synthetic demonstration only; production HTTPS and identity proofing are outside this configuration.

Removing the instance also removes the root disk and Docker runtime data. No live cloud resources exist from this work; a later deployment must have its own teardown/backups decision. Terraform state and `.terraform/` must remain outside the submitted repository.

## Cost assumptions, dated 7 December 2026

No cloud usage or invoice was measured. This is an illustrative USD estimate rather than a live regional quotation:

| Input | Assumption | Monthly allocation |
|---|---:|---:|
| EC2 CPU instance | $0.084/hour × 730 hours | $61.32 |
| gp3 disk | 50 GiB × assumed $0.08/GiB-month | $4.00 |
| Public IPv4 | assumed $0.005/hour × 730 hours | $3.65 |
| Total before transfer, taxes and other charges | assumed always-on host | $68.97 |

At an assumed 30,000 questions/month, host allocation is `$68.97 / 30,000 = $0.002299` per question. At 3,000 questions it is `$0.02299`. Local inference has no model API invoice but consumes this host's CPU/memory. The T3 CPU credit mode is `standard` to avoid assuming unlimited burst credits are free; exhausted credits can reduce speed. These figures do not establish throughput at either volume. Compare current [AWS T3 instance pricing/specifications](https://aws.amazon.com/ec2/instance-types/t3/), [EBS pricing](https://aws.amazon.com/ebs/pricing/), and [VPC/IPv4 pricing](https://aws.amazon.com/vpc/pricing/) in the chosen region before provisioning. Internet egress, backups, DNS/TLS, developer time and optional paid model APIs are not included.

## CI and observed validation

The GitHub Actions workflow runs a mandatory safety/privacy gate before the full Python suite and static checks, builds the frontend independently, and validates Terraform without applying it. A failing required safety or privacy assertion fails its job; no required gate has `continue-on-error`. JUnit reports are retained even when a job fails. CI checks tracked credential/private-state patterns; it is a focused check, not a claim to detect every possible secret.

Model-backed semantic integration tests need one actual embedding model. CI explicitly prepares/caches that model before tests; pytest then runs with Hugging Face offline mode. Provider unit tests fake only their external transport boundaries. No live inference-provider API key or AWS credential is needed for CI. OCR/system tools are installed explicitly. Recorded STT/TTS and native-language review are separate evidence and are not implied by a passing CI run.

Observed locally on 7 December 2026:

- Terraform 1.14.0 binary downloaded from HashiCorp; SHA256 matched the official published checksum.
- `terraform init -backend=false`: exit 0; installed HashiCorp-signed AWS provider 6.75.0. This initializes local provider files only; no cloud resources or credentials were used.
- `terraform fmt -check`: exit 0.
- `terraform validate`: exit 0, “The configuration is valid.”
- Workflow YAML parsed locally, with the three expected jobs; embedded Python snippets compile. The required safety/privacy command is present and no gate uses `continue-on-error`.

An initial validation attempt while provider download was still running reported the missing provider; validation was rerun successfully after initialization. Cloud plan/application, hosted GitHub Actions execution and EC2 cloud-init startup remain unverified. Local syntax validation is not a successful deployment.

An optional manually dispatched `.github/workflows/deploy.yml` demonstrates a CD path. It requires an explicitly configured AWS OIDC role variable and the `demo` environment; configure environment protection/reviewers before enabling it. It plans by default; applying requires the separate `deploy` input. It has not been dispatched or applied. The workflow also requires a preconfigured private encrypted S3 state bucket through TF_STATE_BUCKET; it uses state locking and does not upload state into repository artifacts. Configure IAM/state access and a teardown process before dispatch. It first requires the reusable CI workflow to pass. The local startup path never invokes it.
