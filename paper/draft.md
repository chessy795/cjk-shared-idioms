# Shared on paper, apart in speech: Spoken survival and semantic drift of four-character idioms in Mandarin, Cantonese, Japanese and Korean

Peter Pang, Independent Researcher, Hong Kong, ORCID 0009-0006-5503-0604

Correspondence: Peter Pang, through https://orcid.org/0009-0006-5503-0604

Preprint, December 2026. Data and code: https://github.com/chessy795/cjk-shared-idioms, archived at https://doi.org/10.5281/zenodo.24923220.

## Abstract

Chinese, Japanese and Korean share thousands of four-character idioms written with the same characters, and teaching often treats them as a free gift of transfer. We test that gift against speech by aligning the open idiom inventories of Mandarin (36,886 idioms), Japanese (2,323) and Korean (4,456) into 3,456 shared forms and counting every form in YouTube captions in Mandarin, Cantonese, Japanese and Korean and in 400 million characters of Mandarin in-the-wild speech, controlling for corpus size, spread across videos and idiom-teaching videos. Two language-model families, Claude Haiku 5.5 and Gemini 4 Hydrogen, label the meaning relation of 3,246 shared pairs from native dictionary definitions, with order-swap and mismatch controls. Shared idioms are two to three times as likely as language-only idioms to be alive in speech, and two published Mandarin norms replicate this. Survival barely transfers, since agreement on which idioms are alive is low across languages (κ = 0.10 to 0.35), and Cantonese speech keeps its own Hong Kong forms. The two judge families agree on controls but set the threshold for drift differently (κ = 0.39), so we report drift as a range of 13% to 38% of shared pairs. Drift is no more common among idioms people say than among those they do not. Of the pairs alive in both languages, 22 drift by consensus (18 idioms, only three of them different in core meaning), and speech confirms the difference for few of them. We release the aligned table, per-corpus norms, both families' labels and all code, without any caption text.

## 1 Introduction

Chinese, Japanese and Korean share a large stock of four-character idioms written with the same Chinese characters. A learner who knows 一石二鳥 in Japanese can read 一石二鸟 in Mandarin and 일석이조 (一石二鳥) in Korean. Teachers and textbooks treat such idioms as a free gift of transfer. Two facts limit that gift, since many listed idioms are rarely or never said in everyday speech and some shared forms mean different things in different languages. This paper asks how much of the shared stock a learner will actually hear, and how much of what is heard means the same thing.

East Asian philology has documented the overlap in print. Lee and Lee (2020) compared 7,818 four-character idioms across eight Chinese, Japanese and Korean dictionaries and found 2,236 identical in all three. Sunaoka and colleagues (2012) traced how Chinese idioms were taken up and changed in written Japanese. Bilateral studies listed same-form, different-meaning idioms between Japanese and Chinese (Yu, 2019). This work was done in print and on written sources, and its tables were not released in machine-readable form. It leaves open whether the shared idioms are used in present-day speech, how often their meanings differ at scale, and where Cantonese stands apart from Mandarin.

This paper adds those four pieces. It builds an open alignment of four-character idioms across the dictionaries of Mandarin, Japanese and Korean, counts every aligned form in native speech from YouTube captions and an in-the-wild Mandarin speech corpus, and labels the meaning relation of each shared pair with language models from two families comparing native dictionary definitions. Cantonese enters as a separate spoken variety of the Chinese inventory.

That question breaks into three parts.

1. How many dictionary idioms survive in everyday speech in each language, once corpus size, dispersion and idiom-teaching videos are controlled?
2. Does an idiom that is alive in one language tend to be alive in the others?
3. How often does a shared form carry a different meaning, and how many of those differences involve idioms people actually say?

The result is, to our knowledge, the first open, machine-readable table that aligns shared four-character idioms across Mandarin, Cantonese, Japanese and Korean and gives each aligned form both spoken-frequency norms and semantic-drift labels from two language-model families. The drift labels cover Mandarin, Japanese and Korean, since we found no open Cantonese idiom dictionary with definitions. In brief, about one shared idiom in ten is alive in Japanese speech and one in six in Korean, half are not alive even in 400 million characters of Mandarin speech, survival in one language barely predicts survival in another, between 13% and 38% of shared pairs differ in meaning depending on how strict the judge is, and only 22 consensus drift cells (18 idioms) are alive in both languages.

## 2 Related work

**Cross-lingual alignment of four-character idioms.** Lee and Lee (2020) is the largest print comparison, anchored on Japanese and counting form identity, partial substitution (雨後春筍 vs 雨後竹筍) and order swaps. Sunaoka et al. (2012), from a Waseda, Peking University and Yuan Ze collaboration, traced how Chinese four-character idioms were taken up and changed in written Japanese, using the BCCWJ corpus. The Trilateral Cooperation Secretariat's common vocabulary book marks, for a curated list of shared words and idioms, whether each sense is shared by China, Japan and Korea (TCS, 2018). Tsou (2012) placed quadrisyllabic idioms of several East Asian speech communities in one programme of research using written media. These resources are print or closed, and spoken use lay outside their aims.

**Meaning differences between shared Sino-xenic forms.** The Japanese Agency for Cultural Affairs classified about 2,000 textbook kango as same, overlapping, different or absent in Chinese (Bunkachō, 1978). For idioms, Yu (2019) checked graded lists of Japanese yojijukugo against Chinese dictionaries, idiom by idiom, for form and meaning. Yuen (1999) showed by survey that Hong Kong speakers use habitual idiom forms that differ from Mainland ones. Computational work on false friends has focused on European languages, using embeddings (Uban & Dinu, 2020) or language models.

**Idioms in language technology.** Recent benchmarks cover Chinese, Japanese and Korean idioms as separate monolingual lists. Tang et al. (2024) translated Chinese, Japanese and Korean idioms into English with GPT-4 at the Workshop on Asian Translation. KULTURE Bench (Wang et al., 2024) and Lee et al. (2025) test Korean idioms and Sino-Korean words, and MIDAS (Kim et al., 2025) probes idiom understanding across six languages, including Chinese and Korean. CHENGYU-BENCH (Fu et al., 2025) adds evaluative connotation for Chinese idioms. Aligning forms across languages and measuring speech fall outside what these benchmarks set out to do.

**Spoken frequency norms.** Subtitle norms such as SUBTLEX-CH (Cai & Brysbaert, 2010) and YouTube norms such as TUBELEX (Nohejl et al., 2025) estimate spoken word frequency. Nohejl et al. found that YouTube captions approximate speech well but that a third of the Chinese videos they checked used synthesized speech. Contextual diversity predicts word processing better than raw frequency (Adelman et al., 2006), and dispersion measures such as DP (Gries, 2008) guard against bursty items. Our own spoken norms for multiword expressions in twelve languages (Pang, 2026) showed the same gap for speech, one language at a time.

**Language models as annotators.** Panels of models from different families reduce single-judge bias (Verga et al., 2024), and Calderon et al. (2025) argue that replacing human annotators needs an explicit statistical test against humans. We use two families, report chance-corrected agreement, order-swap consistency and negative controls, and do not claim that model agreement equals human validity.

## 3 Data

### 3.1 Idiom inventories

Each language contributes the four-character idioms its own dictionaries mark as idioms.

- **Mandarin (zh).** 36,886 idioms. 32,726 come from the Chinese inventory of our earlier spoken norms (Pang, 2026), drawn from CC-CEDICT (CC-CEDICT, 2026) and Wiktionary (Ylonen, 2022) entries tagged as chengyu, and 4,160 more from the Xinhua idiom list (chinese-xinhua, n.d., 30,895 entries). Native definitions come from Xinhua.
- **Japanese (ja).** 2,323 yojijukugo. 1,885 come from the Japanese inventory of the same norms (JMdict entries tagged *yoji*, Breen, 2004), 239 more from JMdict, and 199 from Japanese Wiktionary entries in the categories 四字熟語 or 故事成語 (extracted with Wiktextract, Ylonen, 2022). Native definitions come from Japanese Wiktionary.
- **Korean (ko).** 2,295 sajaseong-eo from an openly licensed list of Korean four-character idioms with their hanja (LiF-Lee, 2021), plus 2,161 Urimalsaem nouns whose hanja spell an idiom of the Chinese or Japanese inventory (4,456 in all). Native definitions and hanja come from Urimalsaem (National Institute of Korean Language, 2026), the open dictionary of the National Institute of Korean Language.

The Korean list names no upstream source, so we use it only to mark idiom status and take all Korean text from Urimalsaem. For Korean definitions we apply one fixed rule, under which North Korean, archaic and dialect senses are dropped, nouns come before other parts of speech, and at most the first two senses are kept in Urimalsaem order. Without the rule, the North Korean sense of 同牀異夢 ("pretending to support while opposing in secret") would have counted as drift.

### 3.2 Alignment

All forms are mapped to one key. Mandarin forms go to traditional characters with OpenCC (OpenCC, 2026), Japanese shinjitai go to traditional characters by reversing OpenCC's Japanese variant table, and Korean hanja are already traditional. The key is the simplified-character spelling of the result (OpenCC t2s), with one direct step through the Unihan *kZVariant* field, which joins glyph variants of one abstract character (Unicode Consortium, 2025, UAX #38). We tested transitive closure over Unihan semantic variants and dropped it, since chains of variants joined unrelated characters such as 水 and 光.

A key is *shared* when it appears in at least two inventories and at least one of those marks it as an idiom (a Korean Urimalsaem noun counts only when its Chinese or Japanese partner is a marked idiom). This gives 3,456 shared keys. Of these 446 are in all three languages, 2,154 are Mandarin–Korean only, 677 Japanese–Korean only and 179 Mandarin–Japanese only. Pairwise, 625 keys are shared by Mandarin and Japanese, 2,600 by Mandarin and Korean, and 1,123 by Japanese and Korean. In 313 shared keys the traditional-character spellings still differ in one or more characters (for example 鷄 and 雞, 敎 and 教). All of these are listed in `data/fold_log.csv`. Most are glyph variants, and some come from OpenCC's one-to-many simplified-to-traditional choices (千 to 韆). The simplified key is unaffected by the latter, though a true many-to-one merge such as 后 and 後 could join two different idioms. We found none in the shared set by inspection of the logged pairs, and the list is released for checking.

Our Japanese side is small, since Lee and Lee (2020) start from 7,818 Japanese idioms in three large print dictionaries and our open Japanese sources list 2,323. The Mandarin–Japanese results describe the yojijukugo found in JMdict and Wiktionary, the core a learner's dictionary covers.

### 3.3 Spoken and written corpora

Spoken counts come from native speech only.

| corpus | language | source | size used (million units) | documents |
|---|---|---|---|---|
| zh YouTube | Mandarin | YODAS manual captions (Li et al., 2023) plus human caption tracks and burned-in subtitles read by OCR | 4.7 | 1,995 videos |
| zh Emilia | Mandarin | Emilia ZH in-the-wild speech, Whisper transcripts (He et al., 2024) | 400.5 | 516,786 speakers |
| yue YouTube | Cantonese | Cantonese YouTube machine transcripts (one pooled block, no video ids) plus Hong Kong burned-in subtitles read by OCR | 12.4 (9.4 pooled, 3.0 with video ids) | 1,032 videos + 1 pooled block |
| ja YouTube | Japanese | YODAS manual captions plus caption tracks and OCR | 18.2 | 14,134 videos |
| ko YouTube | Korean | YODAS manual captions plus caption tracks and OCR | 44.7 | 29,329 videos |

Units are Chinese characters, kana and Hangul syllables. The sizes are after explainer videos are removed (Section 4.1). Translated film and TED subtitles are excluded, since in these languages they are mostly translations from English. For a written baseline we use the Leipzig Corpora Collection news sentences (Goldhahn et al., 2012) for Mandarin (12.4 M characters), Japanese (47.7 M) and Korean (46.9 M), and posts from the Hong Kong forum LIHKG (7.7 M characters) as written Cantonese.

The Mandarin YouTube corpus is small and, per Nohejl et al. (2025), Chinese YouTube contains synthetic narration. To cover speech by real speakers we add Emilia, which was built from recordings of real speakers in talk shows, interviews, debates and similar sources, and report both. The two corpora differ in source, transcription method (human captions vs automatic recognition) and size, so their agreement is a convergent check on the Mandarin estimates.

## 4 Methods

### 4.1 Counting and survival

Every form of every key is counted in every corpus with an exact four-character window. Chinese-script corpora are searched for simplified, traditional and Hong Kong spellings of the key. Japanese is searched for the Japanese form and for shinjitai and traditional spellings of the other forms. Korean is searched for the Hangul form of keys that have a Korean entry, matched only at a word start (after a space, punctuation or the line start), so that four syllables at the end of a longer word do not count. Nothing is required after the four syllables, so particles, 하다 and other endings are allowed, and so is a longer word that begins with the same four syllables. The precision check (Section 5.1) found no such case among 60 Korean lines. One Korean idiom has a second Hangul reading in Urimalsaem (明珠暗投), and only its listed form is searched. Chinese and Japanese windows ignore word boundaries.

*Explainer videos.* A video whose captions contain a word about idioms (成语, 四字熟語, 사자성어, HSK, 漢検 and similar) or whose density of distinct idioms is above the 99.5th percentile is removed. Video titles are not available for most of these corpora, so the filter works on the captions themselves. It removed 20 Mandarin, 9 Cantonese, 27 Japanese and 116 Korean videos and 5,154 Emilia speakers.

*Survival.* An idiom is **alive** in a corpus when it is heard in three or more different videos (speakers for Emilia). This requires spread across speakers and channels and keeps one catchphrase-heavy video from making an idiom alive. Cantonese machine transcripts carry no video ids. They make up 9.4 M of the 12.4 M Cantonese units and count as a single document, so Cantonese spread rests on the 3.0 M units of subtitle videos with ids. We also report a Zipf-like value per million characters (Hangul syllables for Korean), with add-one smoothing by the size of that language's inventory after van Heuven et al. (2014), whose Zipf scale counts words. Our values are not on the same scale as word-based norms, and alongside them we give Gries' DP over videos (Gries, 2008).

*Held-out check.* For each corpus we split the videos into two random halves twenty times. An idiom heard in two or more videos of the first half should also be heard in the second half if the label reflects use. We report the share confirmed and, as a baseline, the share of idioms with no hit in the first half that are heard in the second.

*Matched size.* Survival depends on corpus size. For comparisons across languages we draw random sets of videos until a target size is reached (4.5 M units, below the smallest corpus, 6.75 M and 9 M units, 1.5 and 2 times that, and 18 M units, the Japanese size), ten draws per size, and count idioms alive within the draw.

*Precision.* For 60 randomly chosen alive idioms per corpus, one randomly chosen matching line with its neighbours was judged as the idiom in use, a mention of it as a word, or another string (judged by Claude Haiku 5.5 alone with a three-way rubric, which makes this a model check, with results in Section 5.1).

### 4.2 Drift labels

For each shared pair with a native definition on both sides (Mandarin–Japanese 362, Mandarin–Korean 2,302, Japanese–Korean 644, 3,308 in all) a judge reads the idiom and the two definitions and labels the meaning in language B against language A. The six labels follow the Bunkachō (1978) scheme with finer overlap and difference classes, namely SAME, NARROWER, BROADER, SHIFTED, OPPOSITE and UNRELATED. Judges also mark whether the evaluative tone (praise, blame, neutral) differs. The rubric (`judge/RUBRIC.md`) tells judges to ignore character glosses, etymology, source stories and style differences between dictionaries, and to use only the definitions given, not their memory of the idiom. For analysis the labels collapse to three classes, S (same), O (overlap, NARROWER or BROADER) and D (different, SHIFTED, OPPOSITE or UNRELATED), and to a binary same vs drift.

Two model families judge every item independently. Claude Haiku 5.5 (Anthropic) worked through blinded batches of 250 items. Gemini 4 Hydrogen (Google, model id gemini-4-hydrogen-tiered-xhigh, the xhigh reasoning tier), running in the Antigravity agent environment, worked through the same items in batches of 100 within one conversation. Its first eight batches held the stratified random sample used for the agreement statistics. Neither judge had access to the item key, and both were told not to use scripts or heuristics. Items appear in a random order without any mark of their type, and three checks are built in.

- **Order swap.** A seeded 20% of items (648) are shown a second time with A and B exchanged. A consistent judge gives the mirror label (NARROWER becomes BROADER).
- **Negative controls.** Thirty items per language pair (90) pair the idiom's definition in A with the definition of a different idiom in B. A judge should call these different.
- **Cross-family agreement.** We report Cohen's κ and Krippendorff's α between the two families per language pair, on a stratified random sample (150 Mandarin–Japanese, 300 Mandarin–Korean and 150 Japanese–Korean items) and on all items, with the confusion matrix.

Sixty-two items are excluded by a fixed rule because the definition on one side only points to another headword (a variant spelling, a full form, or the root of a Korean adjective), which leaves 3,246 items. The labels compare two dictionaries' definitions without observing how speakers use the idiom, and we call them drift labels only in that sense. The final label of an item is the three-way class when the two families agree, and *disputed* otherwise. We report drift as bounds, where the lower bound counts items both families call O or D and the upper bound items either family does. For idioms within the upper bound that are alive in both languages, we checked spoken use directly by sampling up to four real caption lines per language and judging whether the speaker's use matches that language's dictionary sense (Claude Haiku 5.5, which saw both languages' definitions and could answer that a line fits its own sense, the other language's sense, or both, with results in Section 5.5).

## 5 Results

### 5.1 Most dictionary idioms are not said, and the share depends on corpus size

Table 1 gives, for each corpus, how many idioms of that language's inventory are heard at all and how many are alive.

**Table 1.** Spoken survival of dictionary idioms (full corpora, explainer videos removed).

| corpus | units (M) | inventory | heard at least once | alive (3+ videos) | held-out confirmation | baseline |
|---|---|---|---|---|---|---|
| Mandarin, Emilia | 400.5 | 36,886 | 12,233 (33.2%) | 9,613 (26.1%) | 96.5% | 4.7% |
| Mandarin, YouTube | 4.7 | 36,886 | 3,304 (9.0%) | 1,110 (3.0%) | 76.6% | 2.9% |
| Cantonese, YouTube | 12.4ᵃ | 36,886 | 2,803 (7.6%) | 414 (1.1%) | 59.8% | 1.3% |
| Japanese, YouTube | 18.2 | 2,323 | 440 (18.9%) | 192 (8.3%) | 81.4% | 5.5% |
| Korean, YouTube | 44.7 | 4,456 | 635 (14.3%) | 405 (9.1%) | 92.2% | 2.7% |

ᵃ 9.4 M of the 12.4 M Cantonese units are machine transcripts without video ids, counted as one video, so the alive label rests on 3.0 M units of subtitle videos. *Held-out confirmation* is the share of idioms heard in 2+ videos of a random half of the videos that are heard again in the other half (mean of 20 splits). *Baseline* is the share of idioms with no hit in the first half that are heard in the second.

Even in 400 million characters of Mandarin speech, three in four listed chengyu are not alive and two in three are never heard. The held-out check shows that the alive label carries signal, since in every corpus an idiom alive in one half of the videos turns up again in the other half far more often than an unheard idiom does (60–97% vs 1–6%). Cantonese is the weakest case, since most of its text sits in one pooled block without video ids.

Corpus size drives the absolute shares (Figure 1). In Mandarin the alive share rises from 5.0% at 4.5 M characters to 12.6% at 18 M and 26.1% at 400 M, and the curve has not flattened. A zero count in a small corpus means *not seen at this size*. All comparisons across languages below use matched sizes.

![Figure 1](fig/fig1_curves.png)
**Figure 1.** Share of each inventory alive (3+ videos) in random video subsamples of increasing size. Ten draws per point.

The two Mandarin corpora agree, in that on idioms heard in either, Zipf values correlate at ρ = 0.55 (n = 12,295) between YouTube captions and Emilia speech, and at the same size (4.5 M) the YouTube corpus keeps 2.9% of the inventory alive against 5.0% for Emilia. Emilia is closer to written news (ρ = 0.69) than YouTube is (ρ = 0.30), which fits its talk-show and interview sources and possibly a written-language bias in its automatic transcripts. The removal of explainer videos changed few labels (for example 1,145 to 1,110 alive in Mandarin YouTube, 420 to 405 in Korean). Korean homophones matter little as well, since dropping the 154 Korean idioms that share their Hangul spelling with another Urimalsaem headword moves the Korean alive share from 9.09% to 8.97%. In the precision check (60 random alive idioms per corpus, one random line each), the matched string was the idiom, used or mentioned, in 299 of 300 lines (99.7%, 95% Wilson interval 98.1–99.9%). The one miss was a Japanese idiom inside the name of a therapy. Use in speech, as opposed to talk about the idiom as a word, ranged from 87% of lines in Korean (95% interval 76–93%), where some videos recite idioms or list terms, to 100% in Mandarin YouTube (94–100%). Mandarin Emilia had 92% (82–96%), Cantonese 97% (89–99%) and Japanese 95% (86–98%). With 60 lines per corpus these intervals are wide, and the judge was one model, so the check bounds gross matcher error and no more.

Two published spoken norms agree with these counts (Table 1b). TUBELEX-ZH (36 M words of YouTube subtitles, Nohejl et al., 2025) and SUBTLEX-CH (34 M words of film subtitles, Cai & Brysbaert, 2010) are word-segmented lists, so an idiom that the segmenter split is missing from them and their counts are lower bounds. Counting every written form of each idiom, 13.5% of our Mandarin inventory is alive (3+ videos) in TUBELEX and 7.6% (3+ films) in SUBTLEX-CH. Their sizes are in words, so these shares do not sit directly on our curves in characters. Their counts correlate with Emilia at ρ = 0.74 and ρ = 0.62, and 97% and 99% of the idioms alive in each list are also alive in Emilia. Our small Mandarin YouTube corpus agrees less (ρ = 0.38 and 0.04), as its 4.7 M characters leave most idioms at zero. The Japanese list of TUBELEX could not be used, because its segmenter splits yojijukugo into two words.

**Table 1b.** Convergent check against published Mandarin spoken norms (idioms of our 36,886-item inventory).

| list | size | found | alive (3+ videos / films) | ρ with Emilia | alive there also alive in Emilia | shared vs zh-only odds ratio [95% CI] |
|---|---|---|---|---|---|---|
| TUBELEX-ZH | 36.0 M words | 7,539 | 4,994 (13.5%) | 0.74 | 97% | 2.82 [2.58, 3.08] |
| SUBTLEX-CH | 33.5 M words | 3,586 | 2,815 (7.6%) | 0.62 | 99% | 2.61 [2.34, 2.91] |

### 5.2 Shared idioms survive more, and survival does not transfer

In every language, idioms that are shared with another language are more often alive than idioms found in one language only (Table 2). The odds ratio is about 3 in Mandarin (2.6 and 2.8 in the two published Mandarin lists, Table 1b), 2.1 in Japanese, 1.6 in Korean (using only idioms from the Korean idiom list on both sides) and 2.5 in Cantonese.

**Table 2.** Alive share of shared vs language-only idioms (full corpora, Fisher exact test). The Korean row uses only idioms from the Korean idiom list (2,295 of 4,456), since Urimalsaem-only items enter the inventory only when shared.

| corpus | shared: alive / n | only: alive / n | odds ratio [95% CI] | p |
|---|---|---|---|---|
| Mandarin, Emilia | 1,390 / 2,779 (50.0%) | 8,223 / 34,107 (24.1%) | 3.15 [2.91, 3.41] | < 10⁻¹⁰⁰ |
| Mandarin, YouTube | 210 / 2,779 (7.6%) | 900 / 34,107 (2.6%) | 3.02 [2.58, 3.52] | 5 × 10⁻³⁶ |
| Cantonese, YouTube | 68 / 2,779 (2.4%) | 346 / 34,107 (1.0%) | 2.45 [1.88, 3.18] | 1 × 10⁻⁹ |
| Japanese, YouTube | 138 / 1,302 (10.6%) | 54 / 1,021 (5.3%) | 2.12 [1.53, 2.94] | 3 × 10⁻⁶ |
| Korean, YouTube | 189 / 1,116 (16.9%) | 132 / 1,179 (11.2%) | 1.62 [1.27, 2.05] | 9 × 10⁻⁵ |

Sharing goes with survival at the level of the inventory, yet at the level of the single idiom survival in one language says little about survival in another. With every corpus cut to 18 M units, agreement on the alive label is low for Mandarin–Japanese (Cohen's κ = 0.12) and Mandarin–Korean (κ = 0.10) and fair for Japanese–Korean (κ = 0.35). Among idioms heard in both languages of a pair, raw counts in the 18 M subsamples correlate weakly (Spearman ρ = 0.21 to 0.33, mean of ten draws). The idioms Japanese speakers use most (一生懸命, 中途半端, 試行錯誤, 自画自賛) are not the ones Korean speakers use most (이목구비 耳目口鼻, 승승장구 乘勝長驅, 자유자재 自由自在, 흥미진진 興味津津), and several of each are absent from the other language's dictionary list altogether.

The 446 idioms listed in all three languages show the size of the gap (Figure 2). The cleanest comparison holds the source constant. In YouTube captions at 4.5 M units, 13.6% are alive in Mandarin, 4.8% in Korean and 2.6% in Japanese. At 18 M units, Korean reaches 14.8% and Japanese 9.7%, against 39.0% in Emilia, a Mandarin corpus of a different genre and transcript type. Units are not identical across scripts, since a kana or a Hangul syllable carries less than a Chinese character on average. We did not measure the ratio of units across scripts, so Figure 2 brackets it, and granting Korean and Japanese twice the Mandarin size (9 M units) still leaves them well below Mandarin YouTube at 4.5 M (9.5% and 5.2% vs 13.6%). Korean draws level only at four times the size (14.8%), and Japanese stays below even there (9.7%). Unless a Korean text needs about four times as many units as its Chinese equivalent, the Mandarin lead holds. Only 30 of the 446 are alive in all three full corpora, among them 一石二鳥, 以心傳心, 半信半疑, 四面楚歌, 自由自在 and 起死回生, and four are also alive in Cantonese (不可思議, 喜怒哀樂, 新陳代謝, 自由自在).

![Figure 2](fig/fig2_trilateral.png)
**Figure 2.** The 446 trilateral idioms and their share alive at matched sizes of 4.5 M, 9 M and 18 M units (bars show ±1.96 SD over ten draws, and the dashed line marks Mandarin YouTube at 4.5 M, its full size). The Japanese corpus is 18.2 M units, so its 18 M draws overlap almost completely and their spread is understated.

### 5.3 Cantonese speech keeps fewer chengyu and keeps its own forms

Because most Cantonese text has no video ids, this comparison counts hits where the others count videos. At the Cantonese size (12.4 M characters), Mandarin speech (Emilia) has on average 3,992 chengyu heard three or more times and Cantonese speech 1,125. About 856 are heard this often in both, 3,137 in Mandarin only and 270 in Cantonese only (means over ten Mandarin draws, rounded, so the parts do not sum exactly). A hit threshold lets one bursty video count, so these figures describe occurrence, with spread left unmeasured. Cantonese is no smaller copy of Mandarin, since many of the idioms heard only in Cantonese are Hong Kong forms, and the pairs in Table 3 fall in complementary distribution, as Yuen (1999) found by questionnaire a quarter of a century earlier.

**Table 3.** Hong Kong and Mainland variants of the same idiom (hits / videos or speakers).

| Hong Kong form | Cantonese speech | Mandarin speech (Emilia) | Mainland form | Cantonese speech | Mandarin speech (Emilia) |
|---|---|---|---|---|---|
| 急不及待 | 73 / 14 | 0 | 迫不及待 | 2 / 2 | 3,364 / 3,216 |
| 與時並進 | 17 / 5 | 1 / 1 | 與時俱進 | 0 | 580 / 486 |
| 一家大細 | 48 / 5 | 0 | 一家大小 | 4 / 1 | 39 / 38 |

HKCanCor, a corpus of transcribed Cantonese conversation and radio (Luke & Wong, 2015, with 165,284 characters in the copy we counted), contains 88 idiom types of our inventory. Of these, 68 (77%) are also heard in our Cantonese YouTube corpus, and 31% are alive there, a convergent check given the size difference.

### 5.4 Judges agree on controls and disagree on where drift begins

Both judge families handle the built-in checks well (Table 4). They call 88 and 90 of the 90 mispaired controls different, and give the mirror label on the three-way scale to 94% (Haiku) and 93% (Gemini) of order-swapped items. On the real items they agree on the exact six-way label 72.6% of the time (3,246 items), and Cohen's κ on the three-way scale is 0.39 (α = 0.36), or 0.42 on the stratified random sample. This is moderate agreement, well below each judge's agreement with itself across order swaps (κ = 0.77 for Haiku, 0.87 for Gemini).

**Table 4.** Judge reliability. Swap and agreement figures use the three-way scale. The Haiku swap figure uses its first twelve batches (Section 7).

| | Haiku 5.5 | Gemini 4 Hydrogen |
|---|---|---|
| mispaired controls called different | 88 / 90 | 90 / 90 |
| order-swap twins, same label (κ) | 0.94 (0.77) | 0.93 (0.87) |
| drift share, all items | 13.7% | 37.5% |
| cross-family κ, all items / random sample | 0.39 / 0.42 | |
| cross-family κ on tone (praise, blame, neutral differs) | 0.55 | |

The disagreement has one main shape. Of 135 disagreements on the random sample, 119 are items Haiku calls same and Gemini calls overlap or different. The two families see much the same meanings and set the threshold for drift at different points. Haiku treats a narrower or broader dictionary sense as the same idiom unless the core meaning changes, while Gemini flags any sense present on one side and absent on the other. Where Haiku does flag drift, Gemini agrees on the direction in most cases (precision of Haiku's D against Gemini 0.94 on the sample).

We report drift as a range (Table 5 and Figure 3). Between 13% and 38% of shared idioms differ in meaning across a language pair (overlap or different), and between 5% and 19% differ in core meaning. Mandarin–Korean and Mandarin–Japanese show the most drift, and Japanese–Korean the least, at both bounds. Of all 3,246 items, 2,014 are same by consensus, 197 overlap, 172 different, and 863 are disputed.

**Table 5.** Drift by language pair. Lower bound = both families, upper bound = either family.

| pair | n | overlap or different | different only | consensus S / O / D / disputed |
|---|---|---|---|---|
| Mandarin–Japanese | 351 | 16%–40% | 6%–18% | 212 / 24 / 22 / 93 |
| Mandarin–Korean | 2,275 | 14%–40% | 6%–22% | 1,365 / 128 / 133 / 649 |
| Japanese–Korean | 620 | 11%–30% | 3%–9% | 437 / 45 / 17 / 121 |

![Figure 3](fig/fig3_drift.png)
**Figure 3.** Three-way drift labels per language pair on all judged items, for each family alone and the consensus (white = families disagree).

The expert notes of the trilateral dictionary (TCS, 2018) offer a small outside check. They describe five shared idioms, nine of whose language-pair cells we could judge. Three of the nine cells are differences of evaluative colour, which our rubric folds into OPPOSITE and also records in a separate tone tag. Scoring a flag of either kind as a match, Gemini agrees with the experts in seven cells and Haiku in four. Counting only the three-way label, the figures are five and two. Both families agree with the experts that 朝三暮四 means *fickle* in Chinese and *deceiving with a trick that changes nothing* in Japanese. Only Gemini catches that 他山之石 is help from others in Chinese and a lesson from others' bad conduct in Korean. Both call 八方美人 different between Japanese (*everyone-pleaser*) and Korean (*all-round talent*), which the experts describe as praise against blame. One miss comes from our dictionaries, since the Korean definition of 臨機應變 we used lacks the extra *stopgap* sense the experts describe.

### 5.5 Drift and spoken use

Drift is not more common among idioms people say (Figure 4). Among the 2,383 consensus labels, 13.6% of pair cells alive in both languages drift against 15.6% of the rest (odds ratio 0.85, p = 0.57), and 14.6% of cells alive in at least one language against 16.4% of cells alive in neither (odds ratio 0.87, p = 0.23). The consensus leaves out the 863 disputed items, which are less often alive in both languages (4.3% vs 6.8% of consensus items, p = 0.008). With each family's own labels on all 3,246 items, Haiku shows no difference (14.6% vs 13.7% for alive in both, p = 0.75), and Gemini finds *less* drift among idioms alive in both languages (27.6% vs 38.2%, p = 0.003). Under no labelling is drift more frequent among spoken idioms.

![Figure 4](fig/fig4_risk.png)
**Figure 4.** Drift label by spoken status in the two languages of each pair (alive = 3+ videos or speakers in the full corpora), with disputed items as a fourth row. Shading shows the share within each column on one scale for all panels.

For a learner, the risky set is drift in an idiom used in both languages, and it is small. Of the 199 pair cells alive in both languages, 22 cells (18 idioms) are drift by consensus and 37 are disputed, and 59 cells (50 idioms) are flagged by either family. Spoken weighting shrinks the 369 consensus drift cells to 22. Eighteen of the 22 are overlaps, where one dictionary records an extra or narrower sense. 不可思議 is also a number (10⁶⁴) in Japanese and Korean dictionaries, and 人事不省 also means *without manners* in Korean. Four cells (three idioms) differ in core meaning by consensus (Table 6).

**Table 6.** Idioms alive in both languages of a pair that the two judge families call different, or that the spoken audit confirms as different.

| idiom | pair | consensus | sense in the first language | sense in the second | spoken audit |
|---|---|---|---|---|---|
| 一長一短 | zh–ja, zh–ko | different | prattling on | strengths and weaknesses | not confirmed (Mandarin lines unclear) |
| 橫說豎說 | zh–ko | different | explaining from every side | talking incoherently | confirmed in both |
| 八方美人 | ja–ko | different | everyone-pleaser | all-round talent | confirmed in both |
| 一瀉千里 | zh–ko | disputed | water rushing, prices plunging, fluent writing | a task going ahead without a hitch | confirmed in both |

We then asked whether speech bears out the flagged differences. For the 50 idioms in the upper-bound set, we judged 432 caption lines against both definitions. In 73 lines the use fits only the speaker's own dictionary sense and in 12 only the other language's sense. The other 347 lines (80%) were judged unclear, which covers a use compatible with both definitions and a context too short to tell them apart. The difference shows in both languages for three idioms, two of them consensus cells (橫說豎說, 八方美人) and one (一瀉千里) disputed, while 一長一短 is not confirmed because its Mandarin lines were unclear. Several of the other-sense lines expose gaps in a dictionary. Mandarin speakers use 以心傳心 for any wordless understanding between people, the sense of the Japanese and Korean dictionaries, where Xinhua records only the Zen sense. They use 是是非非 for quarrels and gossip, the Korean sense, where Xinhua gives only *telling right from wrong*. Part of what the judges label as drift is a difference between dictionaries that does not hold between speakers. The audit lines are private, and only their labels are released.

## 6 Discussion

*Shared in print, apart in speech.* Thousands of four-character idioms are listed in two or three of the languages, yet the lists say little about what speakers of each language actually say. Of the idioms listed in all three languages, Mandarin captions keep more alive than Japanese captions at any matched size, and Korean draws level only when given four times the text. Survival in one language barely predicts survival in another, and Cantonese speech, which shares the Chinese inventory, keeps a fraction of Mandarin's survivors along with its own Hong Kong forms. For a learner or a teacher, the listed overlap between two languages is a weak guide to what will be heard. The useful overlap is the small set alive in both, which our release lists for every pair.

*Why shared idioms survive more.* Idioms listed in two languages are two to three times as likely to be alive as idioms listed in one. We read this as selection, in that idioms that crossed into Japanese and Korean were probably already the better-known classical idioms, and the same familiarity keeps them in speech today. Our data cannot separate this from the simpler effect that an idiom in two dictionaries is a more established entry in each. Either reading points the same way for teaching, where a shared idiom is a better first bet than one found in one language only.

*Size matters more than the corpus type.* The share of an inventory that is alive keeps growing with corpus size up to 400 million characters. A single figure such as "3% of chengyu are used" means little without the corpus size, and earlier claims of a dictionary-to-speech gap, including our own (Pang, 2026), are best read as statements about a given size. The curves in Figure 1 let users choose a size and read off the expected coverage.

*Drift is real but its size depends on the judge.* Two model families agree on gross mismatches and on order, and both agree that roughly one shared pair in seven differs in meaning. Past that point they diverge, and the second family finds nearly three times as much drift. The difference lies in a threshold that dictionaries themselves draw unevenly, since an extra sense in one dictionary may be a gap in another. We see no principled way to pick one threshold, so we report both. The lower bound is the safer basis for teaching lists and the upper bound for lexicographers checking entries. The spoken audit adds a caution for both. Some flagged differences are gaps in one dictionary, such as a sense Mandarin speakers use daily that Xinhua does not record, so a drift label is a claim about two definitions until speech confirms it. Human anchors from the print literature are the obvious next step (Section 7).

*Spoken weighting turns a long list into a short one.* Drift is no more common among idioms people use than among those they do not, and under the stricter judge it is less common. A list of false-friend idioms built from dictionaries alone is mostly a list of idioms that are not said in both languages. Weighting by speech in both languages leaves 22 pair cells by consensus, most of them overlaps, and only three idioms that differ in core meaning. For a Japanese or Korean learner of Chinese, or the reverse, this short list and the larger set of shared idioms alive in both languages are the practical output of this paper. The gift of transfer is real on paper, and in speech it comes down to the small set of shared idioms that both sides still say, most of them with the meaning the learner expects.

## 7 Limitations

*A thin human anchor.* Drift labels come from two model families and their agreement. Model agreement shows reliability between judges and says nothing direct about validity. The mispaired controls show that both judges catch gross mismatches, which leaves open whether either judge draws the line between SAME and NARROWER where a lexicographer would. Our only human anchor is the expert commentary on five shared idioms in the trilateral dictionary (TCS, 2018), twelve language-pair cells of which we could judge nine (Section 5.4). Nine cells cannot calibrate a threshold, and we have not run the statistical test of Calderon et al. (2025) for replacing human annotators, which needs a human-labelled sample. Cross-family agreement (α = 0.36) is far below the levels expected of human annotation. For these reasons the released labels are comparisons of two dictionary definitions by two model families, to be read with their agreement statistics, and they stop short of validated judgements of how speakers' meanings differ. A mismatch there can also mean that the dictionary we used lacks the sense the experts describe, since the judges saw only those definitions. A check against the full Bunkachō (1978) and Lee and Lee (2020) lists, which exist only in print, is the first planned extension. Language models understand Korean idioms less well than Chinese ones (Kim et al., 2025, whose six languages do not include Japanese), so Korean drift labels deserve the most caution.

*Definitions are short.* The judges compare at most two senses per language from one dictionary each, and a sense missing from a dictionary cannot be judged. Sixty-two items whose definition on one side only pointed to another headword (a variant spelling, a full form, or the root of a Korean adjective) were excluded by a fixed rule. Dictionaries also contain errors. Japanese Wiktionary glosses 用行舎蔵 (take office when called, withdraw when not) as narrow-minded, which both judges duly called unrelated.

*Judge memory.* Gemini labelled its batches within one conversation, so it may have recognised an order-swapped twin it had seen earlier, and its swap consistency is best read as an upper bound, though it never opened the item key. Haiku labelled batches in separate runs, and the run that labelled its last five batches reported that it had checked repeated idioms against each other, so the Haiku swap check uses its first twelve batches only. Three-way consistency there (0.94) matches that over all batches.

*Spoken text is machine text.* Emilia transcripts and most YouTube captions are automatic. In a human check of TUBELEX, 34% of sampled Chinese videos had synthesized speech, against 3% for English (Nohejl et al., 2025). We removed idiom-explainer videos, counted videos and speakers in place of raw hits, and checked against news text, a second Mandarin corpus and HKCanCor. None of this removes recognition errors that turn a rare idiom into a common phrase or the reverse. The model-judged precision check on 60 lines per corpus bounds this error for alive idioms only.

*Units differ.* Corpus sizes are counted in characters for Chinese and Japanese and in Hangul syllables for Korean. A kana or a Hangul syllable carries less than a Chinese character on average, so at equal unit counts Mandarin covers more speech, and Section 5.2 shows how far the comparison of Mandarin and Korean depends on this.

*Cantonese.* Three quarters of the Cantonese text (9.4 M of 12.4 M characters) are machine transcripts in one pooled block without video ids, and the rest comes from subtitles burned into videos and read by OCR. The alive label rests on those 3.0 M characters, which weakens video dispersion for Cantonese, and its held-out confirmation (60%) is the lowest. Cantonese has no drift labels, because we found no open Cantonese idiom dictionary with definitions.

*Inventory size.* The Japanese inventory (2,323) is small next to the Chinese (36,886) and Korean (4,456) ones, so Japanese counts as shared only those idioms that Japanese dictionaries list. Japanese use of idioms outside these lists is invisible here.

*Korean spelling.* Korean idioms are matched in Hangul at a word start with no constraint on what follows. Homophones were flagged from Urimalsaem as four-syllable headwords, and dropping them changes the alive share by 0.1 points. Longer words that begin with the same four syllables and homophones outside the dictionary cannot be flagged this way. The Korean precision lines showed none, but 60 lines bound this error only loosely.

## 8 Data, code and licences

The release contains the code that rebuilds every number and figure from the local inputs (`scripts/run_all.sh`), the aligned table of 3,456 shared keys, the full inventory of 43,665 idioms with their keys, per-idiom counts, Zipf values, dispersion and alive flags for every corpus, per-video hit counts given as ids and numbers, the blinded judge batches and rubric, both families' raw labels, and the consensus labels. No subtitle, caption or transcript text is released. The precision and false-friend audits used caption lines that stay private, and only their labels are public.

A packaging script (`scripts/12_make_release.py`) builds the public folder. It blanks every Chinese definition, since Xinhua text is withheld until its licence is confirmed, and the blinded judge batches carry a placeholder where that text stood. The Chinese definitions can be rebuilt from the public chinese-xinhua data with the alignment script. The packaging script ends with a scan that fails if any audit caption line or withheld definition appears in a released file. Code is released under the MIT licence. Data carrying Wiktionary or Urimalsaem text, and data derived from the inventories, are released under CC BY-SA 4.0, which they inherit from Wiktionary and Urimalsaem (CC BY-SA 2.0 KR). Counts derived from Emilia sit in a separate file under CC BY-NC 4.0, the licence of Emilia, for research use. `LICENSE-DATA.md` lists the licence of every file.

## Declarations

**Funding.** None.

**Competing interests.** The author declares no competing interests.

**Use of AI tools.** Two language-model families (Claude Haiku 5.5 and Gemini 4 Hydrogen) labelled the meaning relation of shared idiom pairs and judged caption lines in the precision and false-friend audits, as described in Section 4.2. Language models also assisted with code, literature search and with drafting and editing this manuscript. The author checked every reported number against the analysis outputs and is responsible for the content.

## References

Adelman, J. S., Brown, G. D. A., & Quesada, J. F. (2006). Contextual diversity, not word frequency, determines word-naming and lexical decision times. *Psychological Science, 17*(9), 814–823. https://doi.org/10.1111/j.1467-9280.2006.01787.x

Breen, J. (2004). JMdict: A Japanese-multilingual dictionary. In *Proceedings of the Workshop on Multilingual Linguistic Resources* (p. 71 ff.). https://doi.org/10.3115/1706238.1706248

Bunkachō [Agency for Cultural Affairs]. (1978). *Chūgokugo to taiō suru kango* [Kango and their Chinese counterparts]. Ōkurashō Insatsukyoku. (Not seen. Scheme as described in later works citing it.)

Cai, Q., & Brysbaert, M. (2010). SUBTLEX-CH: Chinese word and character frequencies based on film subtitles. *PLoS ONE, 5*(6), e10729. https://doi.org/10.1371/journal.pone.0010729

Calderon, N., Reichart, R., & Dror, R. (2025). The alternative annotator test for LLM-as-a-judge: How to statistically justify replacing human annotators with LLMs. In *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics* (pp. 16051–16081). https://doi.org/10.18653/v1/2025.acl-long.782

CC-CEDICT. (2026). *CC-CEDICT Chinese–English dictionary* [Data set, CC BY-SA 4.0]. MDBG. https://www.mdbg.net/chinese/dictionary?page=cc-cedict

chinese-xinhua. (n.d.). *Xinhua dictionary data: idiom.json* [Data set]. GitHub. https://github.com/pwxcoo/chinese-xinhua

Fu, Y., Huang, Z., Yang, L., Lu, Y., & Dai, Z. (2025). CHENGYU-BENCH: Benchmarking large language models for Chinese idiom understanding and use. In *Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing* (pp. 2355–2366). https://doi.org/10.18653/v1/2025.emnlp-main.119

Goldhahn, D., Eckart, T., & Quasthoff, U. (2012). Building large monolingual dictionaries at the Leipzig Corpora Collection: From 100 to 200 languages. In *Proceedings of the Eighth International Conference on Language Resources and Evaluation (LREC 2012)* (pp. 759–765). https://doi.org/10.63317/4e5i253k8v5a

Gries, S. Th. (2008). Dispersions and adjusted frequencies in corpora. *International Journal of Corpus Linguistics, 13*(4), 403–437. https://doi.org/10.1075/ijcl.13.4.02gri

He, H., Shang, Z., Wang, C., Li, X., Gu, Y., Hua, H., Liu, L., Yang, C., Li, J., Shi, P., Wang, Y., Chen, K., Zhang, P., & Wu, Z. (2024). Emilia: An extensive, multilingual, and diverse speech dataset for large-scale speech generation. In *2024 IEEE Spoken Language Technology Workshop (SLT)* (pp. 885–890). https://doi.org/10.1109/SLT61566.2024.10832365

Kim, J., Shin, Y., Hwang, U., Choi, J., Xuan, R., & Kim, T. (2025). Memorization or reasoning? Exploring the idiom understanding of LLMs. In *Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing* (pp. 21678–21699). https://aclanthology.org/2025.emnlp-main.1099/

Lee, E., Do, H., Kim, M., & Oh, D. (2025). Knowing the words, missing the meaning: Evaluating LLMs' cultural understanding through Sino-Korean words and four-character idioms. *Applied Sciences, 15*(13), 7561. https://doi.org/10.3390/app15137561

Lee, O., & Lee, H. [이옥전, 이향란]. (2020). 日·中·韓 四字成語의 형태적 비교에 관한 일고찰 [A morphological comparison of Japanese, Chinese and Korean four-character idioms]. *Journal of Japanese Culture, 84*, 269–289. https://doi.org/10.21481/jbunka..84.202002.269

Li, X., Takamichi, S., Saeki, T., Chen, W., Shiota, S., & Watanabe, S. (2023). YODAS: YouTube-oriented dataset for audio and speech. In *2023 IEEE Automatic Speech Recognition and Understanding Workshop (ASRU)* (pp. 1–8). https://doi.org/10.1109/ASRU57964.2023.10389689

LiF-Lee. (2021). *idioms: 2,318 Korean four-character idioms and meanings* [Data set, MIT licence]. GitHub. https://github.com/LiF-Lee/idioms

Luke, K. K., & Wong, M. L. Y. (2015). The Hong Kong Cantonese Corpus: Design and uses. In *Linguistic corpus and corpus linguistics in the Chinese context* (Journal of Chinese Linguistics Monograph Series, 25, pp. 312–333). https://repository.hku.hk/handle/10722/266516

National Institute of Korean Language. (2026). *Urimalsaem* [Open Korean dictionary, CC BY-SA 2.0 KR]. https://opendict.korean.go.kr

Nohejl, A., Hudi, F., Kardinata, E. A., Ozaki, S., Riera Machin, M. A., Sun, H., Vasselli, J., & Watanabe, T. (2025). Beyond film subtitles: Is YouTube the best approximation of spoken vocabulary? In *Proceedings of the 31st International Conference on Computational Linguistics (COLING 2025)* (pp. 9566–9585). https://aclanthology.org/2025.coling-main.641/

OpenCC. (2026). *Open Chinese Convert* [Software, Apache 2.0]. https://github.com/BYVoid/OpenCC

Pang, P. (2026). *Listed but unspoken: Cross-linguistic spoken frequency norms for 133,302 dictionary phrases in twelve languages* [Preprint]. Zenodo. https://doi.org/10.5281/zenodo.24893396

Sunaoka, K., Lo, F., Wang, L., & Kang, B. [砂岡和子, 羅鳳珠, 王雷, 姜柄圭]. (2012). BCCWJ で知る東アジア漢字圏四字成語の受容と変容 [Reception and change of four-character idioms in the East Asian character sphere seen through BCCWJ]. In *Proceedings of the 18th Annual Meeting of the Association for Natural Language Processing* (B3-2). https://www.anlp.jp/proceedings/annual_meeting/2012/pdf_dir/B3-2.pdf

Tang, K., Song, P., Qin, Y., & Yan, X. (2024). Creative and context-aware translation of East Asian idioms with GPT-4. In *Proceedings of the Eleventh Workshop on Asian Translation (WAT 2024)* (pp. 1–21). https://doi.org/10.18653/v1/2024.wat-1.1

Trilateral Cooperation Secretariat [TCS]. (2018). *Trilateral common vocabulary dictionary*. Trilateral Cooperation Secretariat. https://tcs-asia.org/data/etcData/PUB_1655945242.pdf

Tsou, B. K. (2012). Idiomaticity and classical traditions in some East Asian languages. In *Proceedings of the 26th Pacific Asia Conference on Language, Information and Computation* (pp. 39–55). https://aclanthology.org/Y12-1003/

Uban, A. S., & Dinu, L. P. (2020). Automatically building a multilingual lexicon of false friends with no supervision. In *Proceedings of the 12th Language Resources and Evaluation Conference* (pp. 3001–3007). https://aclanthology.org/2020.lrec-1.367/

Unicode Consortium. (2025). *Unicode Han Database (Unihan)*, Unicode Standard Annex #38. https://www.unicode.org/reports/tr38/

van Heuven, W. J. B., Mandera, P., Keuleers, E., & Brysbaert, M. (2014). SUBTLEX-UK: A new and improved word frequency database for British English. *Quarterly Journal of Experimental Psychology, 67*(6), 1176–1190. https://doi.org/10.1080/17470218.2013.850521

Verga, P., Hofstätter, S., Althammer, S., Su, Y., Piktus, A., Arkhangorodsky, A., Xu, M., White, N., & Lewis, P. (2024). Replacing judges with juries: Evaluating LLM generations with a panel of diverse models. arXiv:2404.18796. https://arxiv.org/abs/2404.18796

Wang, X., Yeo, J., Lim, J.-H., & Kim, H. (2024). KULTURE Bench: A benchmark for assessing language model in Korean cultural context. In *Proceedings of the 38th Pacific Asia Conference on Language, Information and Computation* (pp. 914–927). https://aclanthology.org/2024.paclic-1.88/

Ylonen, T. (2022). Wiktextract: Wiktionary as machine-readable structured data. In *Proceedings of the 13th Language Resources and Evaluation Conference* (pp. 1317–1325). https://doi.org/10.63317/5cx2hzmhn2ef

Yu, M. [兪鳴蒙]. (2019). 日中四字熟語・成語に関する調査研究 その2 [A study of Japanese yojijukugo and Chinese chengyu, part 2]. Kansai University repository. https://kansai-u.repo.nii.ac.jp/records/19299

Yuen, Y. P. [袁燕萍]. (1999). 中港臺成語習用形式的差異 [Differences in habitual idiom forms in Mainland China, Hong Kong and Taiwan]. *Newsletter of Chinese Language (中國語文通訊), 49*. https://www.cuhk.edu.hk/ics/clrc/crcl_49/yuen.pdf
