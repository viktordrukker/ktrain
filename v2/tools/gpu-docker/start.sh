#!/bin/bash
# First start: get the project, let the owner sign in once. Every start: open the bridge and keep it open.
cd /home/gpu
echo "== Video card"
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader 2>/dev/null || echo "!! The card is not visible. Start the container with --gpus all."
[ -d ktrain/.git ] || git clone -q -b v2-media https://github.com/viktordrukker/ktrain.git || exit 1
cd ktrain
git config user.name "ktrain gpu"; git config user.email "gpu@ktrain.local"
if [ ! -f /home/gpu/.ready ]; then
  echo
  echo "== Один раз: сейчас откроется Claude Code."
  echo "   1) войдите в свой аккаунт (ссылка откроется в браузере, код вставьте сюда);"
  echo "   2) подтвердите, что доверяете папке ktrain;"
  echo "   3) когда появится строка ввода, наберите /exit"
  echo
  read -rp "Нажмите Enter, чтобы начать "
  claude
  [ -f /home/gpu/.claude/.credentials.json ] || { echo "Вход не выполнен. Запустите ещё раз: docker start -ai ktrain-gpu"; exit 1; }
  touch /home/gpu/.ready
fi
echo "== Мост открыт. Окно можно свернуть, закрывать не нужно."
while true; do
  claude remote-control --name ktrain-gpu --permission-mode auto
  echo "Мост закрылся, открываю снова через 10 секунд. Остановить: Ctrl+C"; sleep 10
done
