#!/usr/bin/env bash
# Prepares the local environment (step 3 of ROTEIRO.md). Safe to run again.
cd "$(dirname "$0")"
say() { printf '\n== %s\n' "$*"; }
missing=()

say "1/5 Tools in WSL"
for t in docker make python3 curl; do
  if command -v "$t" >/dev/null; then echo "  ok   $t"; else echo "  MISSING $t"; missing+=("$t"); fi
done
python3 -c "import venv, ensurepip" 2>/dev/null && echo "  ok   python3-venv" || { echo "  MISSING python3-venv"; missing+=("python3-venv"); }
if ((${#missing[@]})); then
  echo; echo "Install what is missing, then run this again:"
  echo "  sudo apt update && sudo apt install -y make python3-venv python3-pip curl"
  [[ " ${missing[*]} " == *" docker "* ]] && echo "  Docker: open Docker Desktop > Settings > Resources > WSL integration > turn on your Ubuntu"
  exit 1
fi

say "2/5 Settings file"
[ -f .env ] && echo "  .env already exists" || { cp .env.example .env && echo "  created .env"; }

say "3/5 Ollama"
OLLAMA_URL=""
for u in http://localhost:11434 "http://$(ip route show default | awk '{print $3}'):11434"; do
  if curl -s -m 3 "$u/api/tags" >/dev/null; then OLLAMA_URL="$u"; break; fi
done
if [ -z "$OLLAMA_URL" ]; then
  echo "  Ollama not reachable from WSL."
  echo "  If Ollama runs on Windows: quit it from the tray, then in PowerShell run:"
  echo "    setx OLLAMA_HOST 0.0.0.0   (then reopen Ollama and run this script again)"
  echo "  Or install it inside WSL: curl -fsSL https://ollama.com/install.sh | sh"
  exit 1
fi
echo "  reachable at $OLLAMA_URL"
sed -i "s#^OLLAMA_URL=.*#OLLAMA_URL=$OLLAMA_URL#" .env
for m in qwen3:8b nomic-embed-text; do
  if curl -s "$OLLAMA_URL/api/tags" | grep -q "\"$m"; then echo "  ok   $m"; else
    echo "  downloading $m (can take a few minutes)..."
    curl -s "$OLLAMA_URL/api/pull" -d "{\"model\":\"$m\",\"stream\":false}" && echo
  fi
done

say "4/5 Python packages"
make setup && echo "  ok"

say "5/5 Local AWS (Floci) and final check"
docker compose up -d && sleep 6
make check
