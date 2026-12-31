Automated Specification Discovery by Comparing Compliant Programs
29 December 2026   •   ACL draft for author review

Start with clean.pdf. Page 1 asks the three questions. Pages 4–8 give the results. Appendix A shows a successful prediction and a mistake. The reference tables are on pages 20–21.

The central question for the authors is what counts as discovery. In this draft a pair of compliant programs can reveal a choice. The evidence alone cannot tell us which answer the user prefers. We supply the alternative programs or the rules for generating them.

AI assistants prepared this revision from the 26 December study. The changes and labels for model forecasts await independent human review. The anonymous clean preview shows all proposals accepted for reading. It does not record approval.

Reviewing the changes

Unzip review-kit.zip before opening changes.html. It works offline. Start with the 28 key changes, which include all four figures and seven tables. All changes opens the full list of 827 proposals. A table and its caption form one choice. Check that the figure and its separately editable caption still agree after a mixed review.

Press A to accept, R to keep the previous version or decline an addition, and U to leave a decision open. Choose Export choices to save your decisions. A partial review leaves every unvisited change undecided. Export before moving to another browser or computer. You can return the exported JSON file for application.

The marked PDF shows old sentences in red and proposals in blue. The reader also shows the earlier figures and tables. Earlier AI suggestions can still appear in black. The original related literature page by Emanuele La Malfa is unchanged.

Applying choices locally

In the unzipped kit, rename an exported review file to choices.json and run this command with Python 3.10 or later.

    python3 -IB apply_decisions.py source changes.json choices.json my-copy --manifest manifest.json

This checks the supplied files and writes a new folder. It leaves undecided suggestions in the manuscript. To see the effect of accepting everything still undecided, add --clean and use a different new folder. Always start from the supplied source. The program refuses to overwrite an existing folder. It does not upload files.

Building and checking the paper

The root document in source is specification.tex. Use pdfLaTeX with BibTeX. The source opens in review mode. The paper-clean-source.zip file contains an optional unmarked reading copy. Both versions use the ACL template. The manuscript remains anonymous.

The dated figure and table scripts include compact inputs. With Python 3.12, ReportLab 4.5.1 and DejaVu Sans, run the following command from the kit.

    python3 -IB source/paper-code/2026-12-29-v1/verify.py

To rebuild the inputs too, pass --study followed by the path to the separate, unpacked 26 December automated-discovery study. The study contains the earlier evidence. This revision adds analyses of the saved results without collecting new model outputs.

To rebuild the offline reader, run the following command.

    python3 -IB tools/build_reader.py changes.json rebuilt.html --key-tags tools/key-tags.txt

The marked source is based on Overleaf revision 7551102. The local revision is 8d282fe. Check for subsequent web edits before combining copies.
