#!/usr/bin/env bash
set -euo pipefail
out=${1:-data/raw}
hf=https://huggingface.co/datasets

get() {
    mkdir -p "$out/$(dirname "$2")"
    [ -s "$out/$2" ] || curl -sSfL --retry 3 -o "$out/$2" "$hf/$1"
}

get KodCode/KodCode-V1/resolve/97d81f0695ddd7c5c02bfe16436db9a17a4a21e5/data/train-00000-of-00015.parquet kodcode/train-00000.parquet
get evalplus/mbppplus/resolve/b2d74c91837c3f2a20c1299ae98133cbe7cfa077/data/test-00000-of-00001-d5781c9c51e02795.parquet mbppplus/test.parquet
get evalplus/humanevalplus/resolve/d32357cf319e50e9c8d8dab5ea876c72b0fd321b/data/test-00000-of-00001-5973903632b82d40.parquet humanevalplus/test.parquet
get bigcode/humanevalpack/resolve/9a41762f73a8cb23bb5811b73d5aab164efcf378/python/test-00000-of-00001.parquet humanevalpack/python.parquet
for s in train test validation prompt; do
    get google-research-datasets/mbpp/resolve/4bb6404fdc6cacfda99d4ac4205087b89d32030c/full/$s-00000-of-00001.parquet mbpp/$s.parquet
done

cd "$out"
sha256sum -c --quiet <<'EOF'
4f572ead849ffed59012afa9a4aabf67add1538792bf49a268c486a75de68724  kodcode/train-00000.parquet
dc20030b3788fccf617444edcb34138ef13d7e4fafd17bfcb8c1279dbb12399b  mbppplus/test.parquet
4436f5c03d77c17e0cbc57543b90665b5c1266f55a43992a5ed7922cd34a7558  humanevalplus/test.parquet
ed5f15d789156e21222bfcd556c425a39042355c84ae1e8b058abd6a3d7f8075  humanevalpack/python.parquet
09d125ca31edacb7800be8c67c45abff618faf0214ff551291817d06bdb914ae  mbpp/train.parquet
566fd53060ffba5766dace1d1e2f4c38906781526de222b0dfbdbc325b696c77  mbpp/test.parquet
3f0ec060987432d99fe8fb409d31e6c67445b208a01741c5583517c80a10fe80  mbpp/validation.parquet
a053e4bb85ceb77430ae80592addb4ca4dc6ba087592f9e04537800ee88b7431  mbpp/prompt.parquet
EOF
echo "raw data verified in $out"
