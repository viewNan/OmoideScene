# Screenshot notes

These images document the existing OmoideScene prototype. They are local demonstration captures, not recordings of a care session or evidence of live service performance.

| Image | Source and preparation |
| --- | --- |
| `01-riverside-photo.png` | Existing Vue interface. The repository's `my_vue_app/public/blackwhite.jpg` black-and-white riverside illustration was selected through the real file input. No recording was made. |
| `02-colour-style.png` | Existing style screen, reached using the interface's Next button. All three illustrations are existing repository assets. The full-colour option (labelled “15年前”) is selected to match the conversation scene. |
| `03-riverside-conversation.png` | Existing conversation screen. A local browser fixture populated the gallery with `my_vue_app/public/colorful.jpg`, a different colour riverside scene consistent with the initial black-and-white river picture, and four fictional Japanese messages about a family spring walk. The transcription, AI reply, voice playback and image generation services were not invoked. |
| `04-riverside-memory-card.png` | A rendered PDF page produced by the existing `AddTextToImage.py` and `GeneratePDFwithImage.py` functions in a temporary workspace. It uses the repository illustration and fictional captions, including a Japanese example-data label. A local Japanese font was supplied under the exporter’s expected font filename for rendering on macOS. |

The browser captures used a 1440 × 1080 viewport. The conversation capture frames the visible controls and omits unused space beneath them. Requests outside the local static preview were blocked. Component state was prepared only in that browser session; the screenshots reflect the current source, including the conversation gallery’s square image panel (maximum 480 × 480 pixels).

Both riverside illustrations are AI-created example scenes, not participant photos or factual reconstructions of a memory. No API keys, real participant names, voices or stories are included.

日本語：このページのスクリーンショットは、既存の画面に展示用データを表示したものです。会話と明信片の文章は架空の例で、実際の利用者の写真・音声・体験談は含みません。外部AIサービスの動作検証や、ケア場面での有効性を示す資料ではありません。

The walkthrough uses one consistent fictional story: walking beside a river with family in spring, looking at cherry blossoms and eating a picnic. The input and conversation show different riverside pictures. The memory card deliberately reuses the conversation picture because it represents the saved output of that same session.
