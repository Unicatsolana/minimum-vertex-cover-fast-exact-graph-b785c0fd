# Candidates — Minimum Vertex Cover: Fast Exact Graph Kernel

Skor = CPU tercepat di antara entry yang exact di semua hidden test
(10 test, 614 graph, 347 graph N=40, cap 1,9 dtk/test). Jawaban =
ukuran minimum vertex cover = N − ukuran maximum independent set (MIS).

Info RULES (mesin tes M4, CPU/test terberat): referensi house
(MIS branch, ambil semua vertex derajat ≤1, branch vertex derajat
terbesar) ≤0,05 dtk; branch&bound prune greedy clique cover ≤0,04;
max-clique complement + coloring bound ≤0,04; vertex-cover branch
(vertex masuk cover atau semua tetangganya) + bound maximal matching
≤0,08; set-based ≤0,30. Branch vertex terendah / ujung edge tanpa
bound = timeout. Practice = 38 graph random regular N=40 derajat
3–13; hidden terberat 1,1–1,8× practice.

## Varian yang diuji

- A. MIS bitmask tanpa bound: reduksi derajat 0/1 (ambil vertexnya ke
  independent set), branch vertex derajat terbesar (masuk IS / keluar),
  rekursi exact mengembalikan ukuran MIS. Gaya referensi house.
- B. MIS branch&bound: A + incumbent greedy IS + upper bound greedy
  clique cover (partisi vertex tersisa jadi clique; IS ≤ jumlah clique),
  prune bila cur + bound ≤ best.
- C. Vertex-cover branch&bound: branch vertex derajat terbesar masuk
  cover atau semua tetangganya masuk; lower bound ukuran maximal
  matching greedy; incumbent greedy cover; reduksi derajat 0/1.
- D. A + memoisasi mask alive + split komponen terhubung.
- E. B + memoisasi + split komponen (bila B/D menjanjikan).

## Benchmark

Practice test kit (38 graph regular N=40) + batch sintetis meniru
komposisi hidden test dari RULES: medium (p 0,20–0,44 + regular
6–14), dense (p 0,41–0,95), sparse (regular 4–6, derajat rata-rata
3–8), planted cover, symmetric (circulant), bipartite/forest, traps
(union cycle/clique, wheel, multipartite, regular 5–9).
CPU time (process_time), bukan cuma wall. Exactness: vs brute force
N≤22 acak + examples kit.

Hasil timing menyusul di bawah setelah pengukuran pertama.

## Hasil pengukuran (VM ini, Python 3.12, CPU process_time, median)

Batch: practice kit + edges kit + sintetis seed-1 (regular38, medium64,
dense64, sparse64, planted64, bip-tree64, sym64, traps64), 588 graph,
solver saja. Detail dan batch seed-2/spesial di TEST_RESULTS.md.

- A. MIS branch tanpa bound: 464 ms (practice 111 ms, 25.714 node).
- B. + incumbent greedy + bound clique cover: 425 ms. Bound matching
  saja 533 ms, tanpa bound 489 ms — clique cover yang menang.
- B + cabang derajat-2 ({v} vs {kedua tetangga}): 366 ms.
- C. Vertex-cover branch + bound matching: 695 ms. Kalah di semua batch.
- D. A + memoization: 522 ms (hit jarang, overhead dict menang).
  A + split komponen tiap node: 1.208 ms (cek konektivitas tiap node
  jauh lebih mahal dari hematnya). Split hanya di root: menang,
  terutama traps (42 → 14 ms) dan planted.
- E. Tidak dibangun apa adanya: komponennya (bound clique cover dari B,
  split dari D) kalah oleh varian H di bawah; memoization ditolak.
- F. Max-clique complement + coloring (list): 1.883 ms, meledak di
  traps (1.402 ms). Versi bitmask-nya cepat di dense (10 ms) tapi tetap
  meledak di graph sparse.
- H. (pemenang) Expand loop ala Tomita di sisi MIS: partisi greedy
  clique cover memberi urutan + bound sekaligus, branch vertex urutan
  clique terbalik (ambil vertex, lalu exclude untuk cabang berikut),
  reduksi derajat ≤1. 247–263 ms; + split root 237 ms.
- Final: H + split root + relabel derajat menaik (hanya densitas
  < 0,35·(N−1) dan rentang derajat > 2; di dense/regular relabel kalah)
  + scan daun digabung ke loop clique cover + parse tabel token.
  197–203 ms total, practice solver 39 ms. Cabang derajat-2 di dalam
  H justru kalah (311 ms), incumbent greedy tidak membayar dirinya,
  cek bipartit+matching, split komplemen, vertex universal, seed
  clique max-degree, sampling kandidat: semua diukur dan ditolak.

Exactness final: 4.000 graph acak N≤22 vs brute force, contoh kit
exact end-to-end. Angka lengkap di TEST_RESULTS.md.
