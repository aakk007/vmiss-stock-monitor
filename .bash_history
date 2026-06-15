 
sudo apt update -y && sudo apt install -y language-pack-zh-hans language-pack-zh-hans-base fonts-wqy-microhei fonts-wqy-zenhei fonts-noto-cjk && sudo locale-gen zh_CN.UTF-8 && sudo tee /etc/default/locale >/dev/null <<'EOF'
LANG=zh_CN.UTF-8
LANGUAGE=zh_CN:zh
LC_ALL=zh_CN.UTF-8
EOF && export LANG=zh_CN.UTF-8 LANGUAGE=zh_CN:zh LC_ALL=zh_CN.UTF-8 && echo "配置完成，执行 sudo reboot 重启生效"

sudo apt update -y && sudo apt install -y language-pack-zh-hans language-pack-zh-hans-base fonts-wqy-microhei fonts-wqy-zenhei fonts-noto-cjk && sudo locale-gen zh_CN.UTF-8 && echo -e "LANG=zh_CN.UTF-8\nLANGUAGE=zh_CN:zh\nLC_ALL=zh_CN.UTF-8" | sudo tee /etc/default/locale && export LANG=zh_CN.UTF-8 LANGUAGE=zh_CN:zh LC_ALL=zh_CN.UTF-8 && echo "配置完成，请执行 sudo reboot 重启"
sudo reboot
locale
date
if [ -f /usr/bin/curl ];then curl -sSO https://download.bt.cn/install/install_latest.sh;else wget -O install_latest.sh https://download.bt.cn/install/install_latest.sh;fi;bash install_latest.sh la1027112
apt list --upgradable
sudo apt update && sudo apt upgrade -y
reboot
curl -sSL https://raw.githubusercontent.com/Wei-Shaw/sub2api/main/deploy/install.sh | sudo bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
echo 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILBqKCVZRMd0MJ2/FQZk2lGKHRXJfavP1rfKuB2ql1Ht codex-gz3-2026-06-09' >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
curl -fsSL https://iepose.com/accel/install.sh | sudo bash
