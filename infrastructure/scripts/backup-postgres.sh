#!/bin/bash
set -euo pipefail

BACKUP_DIR="$HOME/atlas/backups/postgres"
DAILY_DIR="$BACKUP_DIR/daily"
WEEKLY_DIR="$BACKUP_DIR/weekly"
CONTAINER="atlas-postgres"
DB_USER="atlas"
DB_NAME="atlas"
DATE=$(date +%Y%m%d_%H%M%S)
DAY_OF_WEEK=$(date +%u)
FILENAME="atlas_${DATE}.sql"
LOG="$HOME/atlas/logs/backup.log"

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG"
}

log "=== Iniciando backup PostgreSQL ==="

if ! docker exec "$CONTAINER" pg_isready -U "$DB_USER" -d "$DB_NAME" > /dev/null 2>&1; then
  log "ERROR: PostgreSQL no disponible. Backup cancelado."
  exit 1
fi

log "Generando dump: $FILENAME"
docker exec "$CONTAINER" pg_dump -U "$DB_USER" "$DB_NAME" > "$DAILY_DIR/$FILENAME"
chmod 600 "$DAILY_DIR/$FILENAME"
log "Dump completado: $(du -h "$DAILY_DIR/$FILENAME" | cut -f1)"

if [ "$DAY_OF_WEEK" -eq 7 ]; then
  cp "$DAILY_DIR/$FILENAME" "$WEEKLY_DIR/$FILENAME"
  chmod 600 "$WEEKLY_DIR/$FILENAME"
  log "Backup semanal guardado."
fi

DELETED_DAILY=$(find "$DAILY_DIR" -name "*.sql" -mtime +7 -print -delete | wc -l)
log "Backups diarios eliminados (>7 días): $DELETED_DAILY"

DELETED_WEEKLY=$(find "$WEEKLY_DIR" -name "*.sql" -mtime +28 -print -delete | wc -l)
log "Backups semanales eliminados (>28 días): $DELETED_WEEKLY"

LINES=$(wc -l < "$DAILY_DIR/$FILENAME")
if [ "$LINES" -lt 10 ]; then
  log "ADVERTENCIA: Backup con menos de 10 líneas — verificar manualmente."
else
  log "Verificacion OK: $LINES lineas en el dump."
fi

log "=== Backup completado: $DAILY_DIR/$FILENAME ==="
