PY="C:/Users/duong/AppData/Local/Programs/KiCad/10.0/bin/python.exe"
K="$(cmd //c echo %USERPROFILE%)/OneDrive/Tài liệu/KiCad/10.0/3rdparty/plugins/com_github_drandyhaas_kicadroutingtools"
B=ana/mach-nguon-tich-hop.kicad_pcb
export PYTHONIOENCODING=utf-8
"$PY" "$K/py_router/check_weird.py" "$B" --max-print 0 > ana/krt_weird.txt 2>&1; echo "weird exit $?"
"$PY" "$K/py_tools/check_orphan_stubs.py" "$B" > ana/krt_orphan.txt 2>&1; echo "orphan exit $?"
"$PY" "$K/py_tools/check_reference_plane.py" "$B" --json ana/krt_refplane.json > ana/krt_refplane.txt 2>&1; echo "refplane exit $?"
"$PY" "$K/py_tools/check_return_vias.py" "$B" --json ana/krt_retvias.json > ana/krt_retvias.txt 2>&1; echo "retvias exit $?"
"$PY" "$K/py_tools/check_power_drop.py" "$B" --loads ana/loads_pd.json --temp-rise 20 --json ana/krt_pdrop.json > ana/krt_pdrop.txt 2>&1; echo "pdrop exit $?"
