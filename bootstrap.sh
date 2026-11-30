#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SUPERPOWERS_DIR="$ROOT/superpowers"
LAMBDATEST_AGENT_SKILLS_DIR="$ROOT/lambdatest-agent-skills"
IMPECCABLE_DIR="$ROOT/impeccable"
STEIPETE_AGENT_SCRIPTS_DIR="$ROOT/steipete-agent-scripts"
MATTPOCOCK_SKILLS_DIR="$ROOT/mattpocock-skills"
PONYTAIL_DIR="$ROOT/ponytail"
INFERENCE_OPTIMISATION_SKILL_DIR="$ROOT/inference-optimisation-skill"
SKILLS_DIR="$ROOT/skills"
AGENTS_SKILLS_DIR="$ROOT/agents-skills"
AGENTS_SKILLS="$HOME/.agents/skills"
EXCLUDED_SKILLS=(
  autonomous-git-commits
)
MATTPOCOCK_ENGINEERING_SKILLS=(
  codebase-design
  domain-modeling
  prototype
  research
  wizard
)
MATTPOCOCK_PRODUCTIVITY_SKILLS=(
  handoff
  teach
  wait-what
  writing-for-agents
)

is_excluded_skill() {
  local excluded
  for excluded in "${EXCLUDED_SKILLS[@]}"; do
    [[ "$1" != "$excluded" ]] || return 0
  done
  return 1
}

if [[ -d "$SUPERPOWERS_DIR/.git" ]]; then
  git -C "$SUPERPOWERS_DIR" fetch --prune origin
else
  git clone https://github.com/obra/superpowers.git "$SUPERPOWERS_DIR"
fi

if [[ -d "$LAMBDATEST_AGENT_SKILLS_DIR/.git" ]]; then
  git -C "$LAMBDATEST_AGENT_SKILLS_DIR" pull --ff-only origin main
else
  git clone https://github.com/LambdaTest/agent-skills.git "$LAMBDATEST_AGENT_SKILLS_DIR"
fi

if [[ -d "$IMPECCABLE_DIR/.git" ]]; then
  git -C "$IMPECCABLE_DIR" pull --ff-only origin main
else
  git clone https://github.com/pbakaus/impeccable.git "$IMPECCABLE_DIR"
fi

if [[ -d "$STEIPETE_AGENT_SCRIPTS_DIR/.git" ]]; then
  git -C "$STEIPETE_AGENT_SCRIPTS_DIR" pull --ff-only origin main
else
  git clone https://github.com/steipete/agent-scripts.git "$STEIPETE_AGENT_SCRIPTS_DIR"
fi

if [[ -d "$MATTPOCOCK_SKILLS_DIR/.git" ]]; then
  git -C "$MATTPOCOCK_SKILLS_DIR" fetch --prune origin
else
  git clone https://github.com/mattpocock/skills.git "$MATTPOCOCK_SKILLS_DIR"
fi

if [[ -d "$INFERENCE_OPTIMISATION_SKILL_DIR/.git" ]]; then
  git -C "$INFERENCE_OPTIMISATION_SKILL_DIR" pull --ff-only origin main
else
  git clone https://github.com/sybil-solutions/inference-optimisation-skill.git "$INFERENCE_OPTIMISATION_SKILL_DIR"
fi

if [[ -d "$PONYTAIL_DIR/.git" ]]; then
  git -C "$PONYTAIL_DIR" fetch --prune origin
else
  git clone https://github.com/DietrichGebert/ponytail.git "$PONYTAIL_DIR"
fi

# Recreate the generated runtime skill directory from its sources. This is an
# infrastructure link directory; project AI artifacts belong under .agents/.
mkdir -p "$AGENTS_SKILLS_DIR"
find "$AGENTS_SKILLS_DIR" -maxdepth 1 -type l -delete

# Link the upstream Superpowers skills directly into the generated directory.
bash "$ROOT/flatten_superpowers.sh"

# Link selected third-party skills into the generated directory.
ln -sfn "../lambdatest-agent-skills/rspec-skill" "$AGENTS_SKILLS_DIR/rspec-skill"
ln -sfn "$IMPECCABLE_DIR/.agents/skills/impeccable" "$AGENTS_SKILLS_DIR/impeccable"
ln -sfn "../inference-optimisation-skill/skills/inference-optimisation" "$AGENTS_SKILLS_DIR/inference-optimisation"

for name in "${MATTPOCOCK_ENGINEERING_SKILLS[@]}"; do
  ln -sfn "$MATTPOCOCK_SKILLS_DIR/skills/engineering/$name" "$AGENTS_SKILLS_DIR/$name"
done

for name in "${MATTPOCOCK_PRODUCTIVITY_SKILLS[@]}"; do
  ln -sfn "$MATTPOCOCK_SKILLS_DIR/skills/productivity/$name" "$AGENTS_SKILLS_DIR/$name"
done

# Ponytail's skills ship inside its plugin; link them like the other upstreams.
for skill in "$PONYTAIL_DIR"/skills/*/; do
  [[ -f "$skill/SKILL.md" ]] || continue
  ln -sfn "${skill%/}" "$AGENTS_SKILLS_DIR/$(basename "$skill")"
done

# Link local skills last so local overrides win over upstream skill names.
# Skills live in skills/<category>/<name>; agents-skills/ stays flat.
for skill in "$SKILLS_DIR"/*/*/; do
  [[ -f "$skill/SKILL.md" ]] || continue
  skill="${skill%/}"
  name="${skill##*/}"
  is_excluded_skill "$name" && continue
  ln -sfn "../${skill#"$ROOT"/}" "$AGENTS_SKILLS_DIR/$name"
done

mkdir -p "$HOME/.agents"
ln -sfn "$AGENTS_SKILLS_DIR" "$AGENTS_SKILLS"

echo "Skills linked into Codex at $AGENTS_SKILLS"
