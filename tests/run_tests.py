from pathlib import  Path
import subprocess
import sys
test_dir=Path(__file__).resolve().parent
project_dir=test_dir.parent
passed=0
failed=0
for test_file in test_dir.glob("*.txt"):
    if test_file.name.endswith(".expected.txt"):
        continue
    print(test_file.name)
    expected_file=test_file.with_suffix(".expected.txt")
    if not expected_file.exists():
        print("Expected file not found")
        failed+=1
        continue
    expected_output=expected_file.read_text(encoding="utf-8")
    command=[sys.executable,project_dir/"vole.py",test_file]
    result=subprocess.run(command,capture_output=True, text=True)
    if result.returncode !=0:
        print(result.stderr)
        failed+=1
        continue
    actual_output=result.stdout
    if expected_output.splitlines() == actual_output.splitlines():
        print("PASS")
        passed+=1
    else:
        print("FAIL")
        failed+=1
print("Passed:",passed)
print("Failed:",failed)
print("Total:",passed+failed)
if failed>0 or (passed + failed)==0:
    sys.exit(1)
else:
    sys.exit(0)
    