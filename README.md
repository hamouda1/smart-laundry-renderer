# Smart Laundry Renderer

Public, offline image preview for synthetic briefs. Run `python3 render_pin.py example.json pin.svg`. The manual workflow uses a standard Linux runner and needs no credentials. Use the renderer locally for private briefs. The public repository holds no production catalog, account configuration, queue, or publication credentials.

## Offline photo-based batches

Install Pillow 11.3.0 and DejaVu/Liberation fonts on Linux. Run:

```sh
python3 render_photo_batch.py brief.json local-photo.jpg new-output-directory
```

The JSON brief contains a brand, optional header and three-color palette, and ten distinct items with id, category, and design.overlay_headline/design.supporting_text. Use only local photos you have permission to use. Output: ten 1000×1500 JPEG drafts, contact sheet, and SHA-256 manifest. Drafts still require editorial, visual, and permissions review. The tool never contacts Pinterest or writes to a production repository. Never commit private photos or product briefs to this public repository.
