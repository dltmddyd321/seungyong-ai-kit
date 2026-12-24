# obsidian/

옵시디언 노트 작성 규칙과 스킬입니다. 특히 그날 얻은 인사이트를 `Daily Insight/` 폴더에 쌓는 규칙을 담고 있습니다. `./install.sh --with-obsidian`일 때만 설치됩니다.

## 구성

| 경로 | 내용 |
|---|---|
| [skills/obsidian-md](skills/obsidian-md/SKILL.md) | 글·번역·대화 정리·스크린샷을 옵시디언 노트로 만들거나, 기존 노트를 규칙에 맞게 다듬는 스킬. Daily Insight 규칙의 원본 |

규칙은 이 스킬 파일 한 곳에만 둡니다. 다른 문서에 복사하면 한쪽만 고쳐져 어긋나기 쉽습니다.

## Daily Insight 규칙 요약

자세한 내용과 이유(**Why**)는 스킬 파일에 있습니다.

- **노트 하나에 주제 하나**, 파일명은 `YYYY-MM-DD 주제.md` (예: `2026-12-03 슬롭 대백과.md`)
- **하위 폴더 없음.** 분류는 frontmatter로
- **필수 속성:** `title`, `date`, `category`(`개발` / `AI` / `커리어` / `업무` 중 하나), `tags`
- **선택 속성:** `project`, `source`, `author`, `published`
- **본문:** `# 제목` 한 번 → `> [!abstract]` 한 줄 요약 → `##` 섹션. 문제·한계는 `[!warning]`, 팁·교훈은 `[!tip]`, 미검증은 `[!question]`
- **짧은 메모:** `YYYY-MM-DD 짧은 메모.md` 하나에 섹션으로 모음
- **첨부 파일:** Vault 루트 `attachments/`에 `YYYY-MM-DD 주제 N 설명.확장자`로 저장
- **기존 노트 정리:** 형식만 바꾸고 내용은 그대로. 파일명을 바꿀 때는 백링크부터 확인하고, 옛 파일과 대조한 뒤 지움

## 설치 후 할 일

1. 스킬 파일의 `<OBSIDIAN_VAULT>`를 실제 Vault 경로로 바꿉니다. 링크로 연결된 파일이라 저장소 파일이 바뀌므로, 커밋하지 않도록 주의하거나 링크 대신 복사본을 씁니다.
2. 옵시디언 설정 → 파일 및 링크 → "새 첨부 파일의 기본 위치"를 `attachments`로 지정하면, 옵시디언에서 직접 붙여넣은 이미지도 같은 곳에 모입니다.
3. (선택) 공식 Obsidian Connectors를 함께 설치하면 볼트 검색과 Bases·Canvas 작성이 수월해집니다. 저장 위치와 Daily Insight 규칙은 이 스킬이 우선합니다.
   ```bash
   claude plugin marketplace add obsidianmd/obsidian-skills
   claude plugin install obsidian@obsidian-skills
   ```
   그다음 옵시디언 설정 → 일반 → 고급 → "Command line interface"를 켭니다(Obsidian 설치본 1.12.7 이상).
