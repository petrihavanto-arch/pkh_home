# split into 50-page chunks (qpdf)
qpdf --split-pages=50 $1 part-%03d.pdf
for f in part-*.pdf; do docling "$f" --to md --no-ocr --output out; done
cat out/part-*.md >  $1.md

