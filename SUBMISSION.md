# How to commit and submit

Read SUBMISSION_AUDIT.md first. Required files are present, but the documented verification gaps must not be described as completed work.

## 1. Choose which source folder to publish

The running working project is `/home/oxytocin/Documents/pro1/project`. It already contains earlier local commits from development. Those commits have been left intact; no further commit was made for this preparation request.

A clean source copy is prepared at:

`/home/oxytocin/Documents/pro1/submission-ready/kisanvaani`

It contains no `.git`, `.env`, runtime database, downloaded models, node_modules or Terraform state. Use that folder if you want to create every commit yourself from the start. It includes the required AI_LOG.md, source pack, reports and source code. Rename the folder if you prefer; the GitHub repository must be named `kisanvaani-YOUR-NAME`.

**History matters:** the email says reviewers inspect the full history and penalize a single final upload. Starting a new history loses the existing development commits. New commits will correctly show the dates you make them; do not backdate them or imply the earlier checkpoints were met. Keeping the original repository history is also an option.

## 2. Initialize your own history

Run these commands in the clean source copy, not the working project:

```bash
cd /home/oxytocin/Documents/pro1/submission-ready/kisanvaani
git init -b main
git config user.name "Your Full Name"
git config user.email "YOUR-GITHUB-VERIFIED-EMAIL"
```

Use your actual name and GitHub-verified email or GitHub's no-reply address. Do not delete `.git` from the working project.

## 3. Check what will be included

```bash
git status --short
git check-ignore .env
```

The second command should print `.env` if that local file exists; an absent `.env` is also correct. Keep real keys out of source. `.env.example` contains only empty/configuration examples and is intended to be committed.

Before committing, review the staged content after each `git add`:

```bash
git diff --cached --stat
git diff --cached
```

Do not print or share `.env`, and do not use `git add -f .env`.

## 4. Make understandable commits yourself

The following groups describe real parts of the current source. They do not recreate earlier development dates. Use only messages you understand and can explain.

```bash
git add .gitignore .dockerignore .env.example pyproject.toml requirements.txt requirements.lock requirements-dev.txt data spec tasks .specify AGENTS.md
git commit -m "Add assignment data, requirements and project design"

git add services tests evaluation
git commit -m "Add grounded agents, access controls, safety and evaluation"

git add frontend Dockerfile compose.yaml scripts .github infra
git commit -m "Add browser interface and deployment configuration"

git add README.md DATA_QUALITY.md EVALUATION.md AI_LOG.md verification-report.md docs SUBMISSION.md SUBMISSION_AUDIT.md SUBMISSION_EMAIL.txt WEBSITE_GUIDE.md
git commit -m "Document setup, results, limitations and submission steps"

git status --short
git log --oneline
python3 scripts/check_repo.py
```

An empty final status means all intended changes are committed. If a command says there is nothing to commit, inspect `git status`; do not create empty commits just to increase the count. Later fixes deserve their own descriptive commits.

## 5. Create the public GitHub repository

1. Sign into your own GitHub account.
2. Click **New repository**.
3. Name it `kisanvaani-your-name` (replace `your-name`).
4. Choose **Public**.
5. Leave the options to initialize a README, license and .gitignore unchecked; these source files already exist.
6. Create the repository and copy its HTTPS repository URL.

Then, from the clean source folder:

```bash
git remote add origin https://github.com/YOUR-USERNAME/kisanvaani-YOUR-NAME.git
git push -u origin main
```

Replace the URL with the one GitHub gave you. If an origin already exists, inspect `git remote -v` before changing it. GitHub authentication uses its credential manager/token or SSH configuration; do not use your Groq key as a GitHub credential.

## 6. Check the public repository and CI

1. Open the public repository URL, preferably in a signed-out/private browser window, and confirm the files are accessible.
2. Open **Actions → Validate KisanVaani**.
3. Wait for the Python/safety tests, frontend build and infrastructure validation jobs to finish.
4. If a job is red, open its log and fix the failure; do not call it passing until the hosted run is green.
5. Do not trigger the optional deployment workflow merely to submit. Cloud deployment is not required.

Check a published clone in another directory:

```bash
git clone https://github.com/YOUR-USERNAME/kisanvaani-YOUR-NAME.git
cd kisanvaani-YOUR-NAME
cp .env.example .env
```

Edit `.env` locally to set your Groq key, then run:

```bash
bash scripts/start.sh
```

If your current local app is already using port8080, stop it with `docker compose down` from its own folder before this check, or use a separate Compose project and a different APP_PORT. Never delete the original data/model volumes just to test a clone.

## 7. Get the final commit hash

After every final fix is committed and pushed:

```bash
git status --short
git rev-parse HEAD
```

Copy the entire hash printed by the second command. Confirm GitHub's latest `main` commit matches it. Do not use an older snapshot/hash file from the working folder.

If you change any submitted file afterward:

```bash
git add PATHS-YOU-CHANGED
git commit -m "Describe the final fix"
git push
git rev-parse HEAD
```

Use this new hash in the email. The final email hash must identify exactly what the reviewer can clone.

## 8. Send the submission

Use **Reply** on the original assignment email to `corporate@hiyakusystems.com`. Copy SUBMISSION_EMAIL.txt and replace the repository URL, hash and your name. The required run command is:

`bash scripts/start.sh`

Attach/link the optional five-minute demo only if you recorded it. A repository URL is required; a ZIP does not replace it. Do not send an API key or `.env` file.

## 9. Prepare for the walkthrough

Explain the fixed business clock; row-level privacy; source-backed numbers; versioned/OCR policy facts; domain tools and final safety gate; Groq candidates versus deterministic final responses; restricted expert next steps; and the actual evaluation/voice limitations. The assignment says you may be asked to change the system live without AI help.
