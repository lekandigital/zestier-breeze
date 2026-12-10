#!/bin/sh
# exit 1 (and say so) when the data volume has less than ${1:-1200} MB free
need=${1:-1200}
free=$(df -m /System/Volumes/Data | awk 'NR==2{print $4}')
if [ "$free" -lt "$need" ]; then echo "DISK LOW: ${free} MB free (< ${need}); not starting" >&2; exit 1; fi
echo "disk ok: ${free} MB free"
