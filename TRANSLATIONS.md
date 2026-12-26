# 翻訳管理 / Translation management

[日本語版](ja/index.md) · [English version](en/index.md) · [CI results / 同期チェック結果](https://github.com/HaruNegami/math-research-commons/actions/workflows/translation-sync.yml)

## 日本語

日本語・英語のいずれからも改善を提案できます。どちらかを常に優先するわけではありません。

| 言語 | 管理対象 |
| --- | --- |
| 日本語 | `ja/index.md`、`ja/references/index.md`（自動チェック対象） |
| English | `en/index.md`、`en/references/index.md`（自動チェック対象） |
| その他 | 有志による翻訳を歓迎。追加時に対象・担当・参照版を記録する。 |

### 編集の流れ

1. 対応する章の `<!-- sync: ... -->` ID を両言語でそろえたまま編集します。新しい章は両方に同じIDを追加します。参考文献ページは同期記録上 `references-` を先頭に付けます（例：`record references-writing`）。
2. 内容の変更は原則として同じPRで両言語に反映します。翻訳がまだできない場合は、Issueで章ID・変更内容・参照版を記録し、翻訳協力を募ってから統合します。
3. 両言語の意味を読み比べた後、対象の章を記録します。例えば文献調査の章なら次のコマンドです（Python 3のみ必要）。

   ```sh
   python3 .github/scripts/translation_sync.py record literature
   python3 .github/scripts/translation_sync.py check
   ```

   言語固有の誤字や表現の修正で、もう一方の内容を変更する必要がない場合は、理由を添えて記録できます。

   ```sh
   python3 .github/scripts/translation_sync.py record literature --reason "英語版の誤字のみ修正"
   ```

   複数の章IDも指定できます。全章の確認・章の追加削除や順序変更には `record all` を使えます。未確認の箇所をまとめて承認するためのコマンドではありません。
4. 本文と更新された `.github/translation-sync.json` を同じPRに含め、チェック結果と人による翻訳レビューを確認します。Pythonを使わない参加者は本文だけの提案も歓迎します。管理者が確認後に記録を更新します。

GitHub Actions は本文の章ID・順序、記録した指紋（SHA-256）、片方だけの変更理由をチェックします。失敗した場合は Actions の結果の表に該当章が表示されます。初版は2026年12月26日の既存の両言語版を記録しています。

**注意:** このチェックは変更漏れの検出を補助するもので、翻訳の正確さや数学的妥当性を証明するものではありません。実質的な差異を見つけた場合は、チェックが通っていても修正提案を歓迎します。AIによる翻訳補助も歓迎しますが、文脈・数学用語・引用を人が確認してください。翻訳は自動公開されません。

## English

Either language may be the starting point for an improvement; neither automatically takes precedence.

| Language | Tracking |
| --- | --- |
| Japanese | `ja/index.md`, `ja/references/index.md` (automated checks) |
| English | `en/index.md`, `en/references/index.md` (automated checks) |
| Other languages | Volunteer translations welcome; document scope, contributors and reference version when added. |

### Workflow

1. Keep matching `<!-- sync: ... -->` section IDs in both guides. Add the same ID in both for a new section. Sections of the references page use the `references-` prefix in the sync record (for example, `record references-writing`).
2. Make substantive changes to both versions in the same PR where possible. If translation is not yet available, open an issue with the section ID, proposed change and reference version, and seek translation assistance before merging.
3. Compare the meaning of the two versions, then record the reviewed section. For the literature section, for example (only Python 3 is needed):

   ```sh
   python3 .github/scripts/translation_sync.py record literature
   python3 .github/scripts/translation_sync.py check
   ```

   For a language-specific spelling or wording fix that does not require changing the other version, record the reason:

   ```sh
   python3 .github/scripts/translation_sync.py record literature --reason "English spelling correction only"
   ```

   Multiple IDs can be specified. Use `record all` for a full review or when adding, removing or reordering sections. Do not use it to approve unchecked passages.
4. Include the edited guides and updated `.github/translation-sync.json` in the same PR. Check the CI result and human translation review. Contributions without Python are welcome; maintainers can update the record after review.

GitHub Actions checks section IDs and order, recorded SHA-256 fingerprints, and explanations for one-language changes. The Actions summary identifies affected sections on failure. The initial record captures the existing Japanese and English guides dated 26 December 2026.

**Important:** This detects unrecorded edits, not semantic equivalence or mathematical validity. Report substantive differences even if a check passes. AI-assisted translation is welcome, but people should review context, mathematical terminology, and citations. Translations are not automatically published.
