#!/usr/bin/env bash
# Исправление ошибки flatpak update:
#   org.freedesktop.Platform.codecs-extra/x86_64/25.08-extra — «Нет такого файла или каталога»
#
# Запуск на вашем ПК (РЕД ОС / Debian / Ubuntu):
#   curl -fsSL ... | bash
#   или: bash fix-flatpak-flathub-update.sh
#
# Безопасно: не удаляет приложения, только чинит кэш metadata и докачивает runtime.

set -euo pipefail

log() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!>\033[0m %s\n' "$*"; }
die() { printf '\033[1;31mERR:\033[0m %s\n' "$*" >&2; exit 1; }

command -v flatpak >/dev/null 2>&1 || die "flatpak не установлен. Установите: sudo apt install flatpak  (или dnf install flatpak на РЕД ОС)"

# --- режим: system (sudo) или user ---
MODE="system"
if [[ "${1:-}" == "--user" ]]; then
  MODE="user"
elif [[ "${1:-}" == "--system" ]]; then
  MODE="system"
elif [[ -d "$HOME/.local/share/flatpak" && ! -d /var/lib/flatpak/repo ]]; then
  MODE="user"
fi

if [[ "$MODE" == "system" ]]; then
  [[ "$(id -u)" -eq 0 ]] && SUDO="" || SUDO="sudo"
  REPO="/var/lib/flatpak/repo"
  REPAIR=(flatpak repair --system)
  UPDATE=(flatpak update -y)
  INSTALL=(flatpak install -y flathub)
  REMOTE_MODIFY=(flatpak remote-modify flathub --url=https://flathub.org/repo/flathub.flatpakrepo)
else
  SUDO=""
  REPO="$HOME/.local/share/flatpak/repo"
  REPAIR=(flatpak repair --user)
  UPDATE=(flatpak update --user -y)
  INSTALL=(flatpak install --user -y flathub)
  REMOTE_MODIFY=(flatpak remote-modify --user flathub --url=https://flathub.org/repo/flathub.flatpakrepo)
fi

log "Режим: $MODE"
log "Версия flatpak: $(flatpak --version)"

# --- flathub remote ---
if ! flatpak remotes | grep -qw flathub; then
  log "Добавляю remote flathub…"
  if [[ "$MODE" == "system" ]]; then
    $SUDO flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
  else
    flatpak remote-add --if-not-exists --user flathub https://flathub.org/repo/flathub.flatpakrepo
  fi
else
  log "Обновляю URL flathub…"
  "${REMOTE_MODIFY[@]}"
fi

log "Обновляю каталог приложений (appstream)…"
flatpak update --appstream || warn "appstream update завершился с предупреждением — продолжаю"

# --- очистка битого кэша ---
if [[ -d "$REPO" ]]; then
  log "Очищаю временные файлы и кэш ссылок flathub…"
  $SUDO rm -rf "$REPO/tmp/"* 2>/dev/null || true
  $SUDO rm -rf "$REPO/refs/remotes/flathub" 2>/dev/null || true
else
  warn "Каталог repo не найден: $REPO (возможно, flatpak ещё не использовался)"
fi

# --- repair ---
log "Запускаю flatpak repair…"
if [[ "$MODE" == "system" ]]; then
  $SUDO flatpak repair --system
else
  flatpak repair --user
fi

# --- codecs-extra и Platform 25.08 (частая причина обрыва update) ---
log "Проверяю / устанавливаю runtime 25.08 и codecs-extra…"
"${INSTALL[@]}" org.freedesktop.Platform//25.08 org.freedesktop.Platform.codecs-extra//25.08-extra || \
  warn "Прямая установка runtime не удалась — попробуем только update"

# --- полное обновление ---
log "Запускаю flatpak update…"
"${UPDATE[@]}"

log "Удаляю неиспользуемые старые runtime…"
flatpak uninstall --unused -y 2>/dev/null || true

log "Готово. Установленные runtime (codecs-extra):"
flatpak list --runtime 2>/dev/null | grep -E 'codecs-extra|Platform.*25\.08' || true

log "Повторная проверка update:"
"${UPDATE[@]}"

echo
log "Если ошибок нет — flatpak update работает."
