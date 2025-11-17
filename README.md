# Epic: Export & Sharing (RIO-4)

**Assignee:** Mahanth Gowda

## Stories Assigned

### RIO-18: Advanced Export Features
- Enhance PDF export with images and nutrition info
- Implement DOCX export using python-docx
- Add JSON export for recipe data portability
- Implement shareable recipe links with UUID tokens
- Add email sharing functionality
- Create print-friendly CSS/HTML views
- Add batch export for multiple recipes
- Implement QR code generation for recipe sharing
- Add social media sharing buttons (WhatsApp, Facebook)
- Create recipe export API endpoint

## Files to Modify/Create

### Core Files (Already Included)
- `epic_export_share.py` - Export & sharing module

### New Modules to Create
- `export/pdf_generator.py` - Enhanced PDF generation
- `export/docx_generator.py` - DOCX export
- `export/json_exporter.py` - JSON export
- `export/share_link_manager.py` - Shareable links
- `export/email_sender.py` - Email sharing
- `export/qr_generator.py` - QR code generation

## APIs to Expose

```python
# PDF Export
export_recipe_to_pdf(recipe: dict, include_nutrition: bool) -> str
export_multiple_recipes_pdf(recipe_ids: List[int]) -> str

# DOCX Export
export_recipe_to_docx(recipe: dict) -> str

# JSON Export
export_recipe_to_json(recipe: dict) -> str
export_user_cookbook_json(user_id: int) -> str

# Share Links
generate_share_link(recipe_id: int, expiry_days: int) -> str
get_recipe_from_share_link(token: str) -> Optional[dict]

# Email Sharing
send_recipe_email(recipient: str, recipe: dict, format: str) -> bool
```

## Dependencies
- fpdf
- python-docx
- qrcode
- pillow (for QR code image generation)
- email-validator

## Testing
- Unit tests for each export format
- Integration tests for email sending
- Validation tests for share links
