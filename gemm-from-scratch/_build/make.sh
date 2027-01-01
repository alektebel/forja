#!/bin/sh
# Regenerate everything the learner gets from the sources: lessons.json, gemm.c, the stage pages.
set -e
cd "$(dirname "$0")/.."
python3 _build/lessons.py
python3 _build/make_template.py
rm -rf stages
cd .. && python3 -c "import sys; sys.path.insert(0, '.'); from codecraft import guide, manifests; print(len(guide.write_course_guides(manifests.load('gemm-from-scratch'), force=True)), 'pages')"
