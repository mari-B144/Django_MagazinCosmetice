#!/bin/bash
python3 manage.py backup_insert
cp backup_insert.sql "backup_$(date +%Y%m%d_%H%M).sql"