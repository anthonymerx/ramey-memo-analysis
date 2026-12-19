# Optional full reproduction

This folder holds the original analysis pipeline. For the self-contained numerical audit use the parent README.

Use a fresh copy of this directory as the working directory. These commands write intermediate data to the working directory. Requirements for an exact replay are Windows, PowerShell 7 with System.Drawing, Node.js, Python 3 with NumPy and the same Windows font versions. The two JPEG files are the sources credited in the parent README. The second JPEG came from image object 81 of the journal PDF, copied through the line ending immediately preceding endstream. Use the grayscale data in the parent directory for a portable run.

```powershell
$env:OPENBLAS_NUM_THREADS = '2'
./read.ps1 memo.jpg
./read.ps1 fig81.jpg
python register.py
node stats.cjs
python cells.py
python templates.py
python checks.py
python verify_inputs.py
python export_templates.py
```

The optional font OCR A Extended was absent in the original run. Only the regular and bold styles of Arial, Consolas, Courier New, Georgia, Lucida Console and Times New Roman were used. No font files are distributed. Ensure that there are exactly 12 generated .font arrays before the template step. The template script reuses an existing scores.npy so start in a fresh extracted folder. The original exploratory dictionaries include incomplete words, spelling variants and deliberate decoys. The validated scores are stored in audit.json. Only the two individual reproductions feed the audit. The extra combined view displayed by some original scripts is not an independent observation.

The original boxes and scores are retained for comparison with the first analysis. The new line-2 spacing grid in the parent directory uses neither centers.json nor the original inferred characters. The pre-existing registration simply maps samples from B into A's coordinate frame.
