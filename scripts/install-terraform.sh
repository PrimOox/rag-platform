#!/usr/bin/env bash
# Installs Terraform into ~/.local/bin (no sudo). Run once inside WSL.
set -e
command -v terraform >/dev/null && { terraform version | head -1; exit 0; }
V=$(curl -fsS https://checkpoint-api.hashicorp.com/v1/check/terraform | python3 -c "import sys,json; print(json.load(sys.stdin)['current_version'])")
echo "installing Terraform $V"
mkdir -p ~/.local/bin && cd /tmp
curl -fsSLo tf.zip "https://releases.hashicorp.com/terraform/${V}/terraform_${V}_linux_amd64.zip"
python3 -c "import zipfile; zipfile.ZipFile('tf.zip').extract('terraform', '$HOME/.local/bin')"
chmod +x ~/.local/bin/terraform && rm tf.zip
grep -q '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
~/.local/bin/terraform version | head -1
