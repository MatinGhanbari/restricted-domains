#!/usr/bin/env bash
# Download pinned sing-box and mihomo releases into .tools/.
set -euo pipefail

SING_BOX_VERSION="${SING_BOX_VERSION:-1.14.13}"
MIHOMO_VERSION="${MIHOMO_VERSION:-1.19.36}"
mkdir -p .tools

curl -fsSL -o .tools/sing-box.tar.gz \
  "https://github.com/SagerNet/sing-box/releases/download/v${SING_BOX_VERSION}/sing-box-${SING_BOX_VERSION}-linux-amd64.tar.gz"
tar -xzf .tools/sing-box.tar.gz -C .tools
cp ".tools/sing-box-${SING_BOX_VERSION}-linux-amd64/sing-box" .tools/sing-box

curl -fsSL -o .tools/mihomo.gz \
  "https://github.com/MetaCubeX/mihomo/releases/download/v${MIHOMO_VERSION}/mihomo-linux-amd64-v${MIHOMO_VERSION}.gz"
gunzip -f .tools/mihomo.gz
chmod +x .tools/mihomo

.tools/sing-box version | head -n 1
.tools/mihomo -v
