# German Flashcard Web App

A modern web-based flashcard application for learning German using spaced repetition and the SM-2 algorithm. 

## Features

- ✅ **SM-2 Spaced Repetition Algorithm** - Optimized review scheduling based on difficulty
- ✅ **6-Level Status System** - New → Unknown → Hard → Medium → Memorized → Perfectly Memorized
- ✅ **Interactive Card Flipping** - Smooth 3D flip animations
- ✅ **Real-time Progress** - Track mastery percentage and learning progress
- ✅ **Deck Management** - Create, merge, reset, archive, restore, import, and export decks
- ✅ **Deck Folders** - Group decks into folders; folders are shown on the home page
- ✅ **Card Editor** - Add, edit, and delete flashcards
- ✅ **Card Status** - Review ratings and reset selected or all cards
- ✅ **Dark Mode** - Switch themes with the setting remembered on your device
- ✅ **Continuous Study** - Prioritize due cards, then practice the rest until mastered
- ✅ **Progress Visualization** - Doughnut charts showing card distribution
- ✅ **Modern UI** - Material Design-inspired interface with gradient buttons
- ✅ **Responsive Design** - Works on desktop and mobile devices

## Deploying to Render

The repository includes a `render.yaml` Blueprint configuration. In Render, create a
new Blueprint and select this repository. Render will build and serve the frontend
and Flask API together; the deployed URL works on phones and computers.

For data that must survive deploys and restarts, create a Render PostgreSQL database
and set the web service's `DATABASE_URL` environment variable to its **internal**
connection URL. Without that setting, the app uses SQLite, which is not persistent
on Render's free web-service filesystem.

## Deploying to Vercel

Import this repository into Vercel and keep the project root set to the repository
root. Vercel detects the Flask entrypoint in `index.py`, installs the root
`requirements.txt`, serves files from `public/`, and routes application requests
to Flask. No frontend build command is needed.

### Create and connect the database

Vercel's old Postgres product is no longer available for new projects. Use the
[Neon Postgres Marketplace integration](https://vercel.com/marketplace/neon):

1. Install Neon from the Vercel Marketplace and choose **Create New Neon Account**.
2. Create the database, then connect it to this Vercel project.
3. Select the Production and Preview environments (and Development if needed).
   Keep the default environment-variable names so Neon supplies `DATABASE_URL`.
4. Redeploy the project after connecting the database.

The app connects to PostgreSQL through `DATABASE_URL` and automatically creates
the `folders`, `decks`, and `flashcards` tables on startup. Vercel's filesystem is ephemeral,
so SQLite is only for local development. If the app reports that `DATABASE_URL`
is missing, verify that Neon is connected to the correct Vercel project and
deployment environment.

Existing data in a local SQLite database is not copied automatically. Export
decks to CSV from the local app, then import those CSV files in the deployed app.

The app currently has no login or access control. Anyone who can reach the deployed
URL can view, change, archive, and reset its decks, so don't store private data or share the
URL until authentication is added.

## Project Structure

```
repository-root/
├── requirements.txt
├── render.yaml
├── index.py
├── vercel.json
├── public/                 # Static frontend served by Vercel
└── Flash_card_app/web_app/
    └── backend/             # Flask REST API (also serves the frontend locally)
        ├── app/
        └── run.py
```

## Installation & Setup

### Requirements
- Python 3.9+
- pip

### Start the complete web app

From the repository root, install dependencies and start Flask:
```bash
pip install -r requirements.txt
cd Flash_card_app/web_app/backend
python run.py
```
Open `http://localhost:5000`. Flask serves both the React frontend and API; no separate
frontend server or build step is needed.

## API Endpoints

### Decks
- `GET /api/decks` - Get active decks
- `GET /api/decks/archived` - Get archived decks
- `POST /api/decks` - Create a new deck in a folder (`folder_id` required)
- `POST /api/decks/merge` - Merge selected decks into a new deck (`folder_id` required)
- `GET /api/decks/<id>` - Get deck details
- `PUT /api/decks/<id>` - Update deck
- `DELETE /api/decks/<id>` - Archive deck, keeping its cards and progress
- `POST /api/decks/<id>/restore` - Restore an archived deck
- `GET /api/decks/<id>/stats` - Get deck statistics

### Folders
- `GET /api/folders` - Get folders and their active deck counts
- `POST /api/folders` - Create a folder (`name`)
- `PUT /api/folders/<id>` - Rename a folder (`name`)
- `DELETE /api/folders/<id>` - Delete a folder and move its decks to Unfiled

### Flashcards
- `GET /api/decks/<id>/cards` - Get all cards in deck
- `GET /api/decks/<id>/cards?due_only=true` - Get only due cards
- `POST /api/decks/<id>/cards` - Create new card
- `GET /api/cards/<id>` - Get card details
- `PUT /api/cards/<id>` - Update card
- `DELETE /api/cards/<id>` - Delete card
- `POST /api/cards/<id>/rate` - Rate card (updates SM-2)
- `POST /api/cards/<id>/reset` - Reset card
- `GET /api/decks/<id>/random-card` - Get a weighted study card (`include_all=true` includes non-due cards)
- `POST /api/decks/<id>/bulk-reset` - Reset all cards
- `GET /api/decks/<id>/export.csv` - Export a deck with study progress

### Import
- `POST /api/decks/import-csv` - Import flashcards from CSV file

**CSV Import Request:**
```json
{
    "deck_name": "My Deck",
    "folder_id": 1,
    "file_content": "base64_encoded_csv_content"
}
```

CSV imports require the destination folder's `folder_id`.

**CSV Format Expected:**
- Column 1: German word
- Column 2: English definition
- Optional header row (auto-detected)
- Optional repetitions, interval, ease factor, and next-review date columns

CSV exports include all six columns so importing an exported deck preserves study progress.

**Response:**
```json
{
    "success": true,
    "deck_id": 1,
    "deck_name": "My Deck",
    "imported_cards": 50,
    "skipped_rows": 2,
    "message": "Imported 50 cards into 'My Deck'"
}
```

### System
- `GET /api/health` - Health check

## Database

The application uses SQLite locally and supports PostgreSQL through `DATABASE_URL` in production.
Vercel requires `DATABASE_URL` because its function filesystem is ephemeral.
The SQLite database file is automatically created in the backend instance directory.

### Models

**Deck**
- id (Integer, PK)
- folder_id (Integer, FK, nullable for legacy/unfiled decks)
- name (String, unique)
- description (String)
- is_archived (Boolean) - Whether the deck is hidden from normal study
- created_at (DateTime)
- updated_at (DateTime)

**Folder**
- id (Integer, PK)
- name (String, unique)
- created_at (DateTime)

**FlashCard**
- id (Integer, PK)
- deck_id (Integer, FK)
- word (String) - German word
- definition (Text) - English definition
- reps (Integer) - Successful repetitions
- interval (Integer) - Days until next review
- ef (Float) - Ease factor (1.3-5.0)
- next_due (Date) - Next review date
- created_at (DateTime)
- updated_at (DateTime)

## SM-2 Algorithm Implementation

The SM-2 algorithm updates cards based on quality ratings:

**Quality Values:**
- 0 = Unknown (ef = 1.4)
- 1 = Hard (ef = 1.7)
- 2 = Medium (ef = 2.0)
- 3 = Memorized (ef = 2.5)
- 5 = Perfectly Memorized (ef = 2.8)

**Spaced Repetition Intervals:**
- First repetition: 1 day
- Second repetition: 6 days
- Subsequent: interval × ease factor

## Usage Guide

### Creating Folders and Decks
1. Click **"Add Folder"** on the home page and name the folder
2. Open the folder
3. Click **"New Deck"**, enter a name and optional description
4. Click **"Create Deck"**

The home page shows folders rather than individual decks. Existing decks without a
folder appear in **Unfiled**. Use Deck Manager to move those decks into a folder.

### Importing from CSV File
1. Open a folder from the home page
2. Click **"📥 Import CSV"**
3. Enter a deck name and select your CSV file
4. Your CSV should have:
   - **Column 1:** German words
   - **Column 2:** English definitions
   - Optional header row (auto-detected)
5. Preview shows first 3 rows
6. Click **"Import Deck"** to import all cards

To import a folder, click **"Import a Folder of CSVs"** and select a folder.
Each CSV in that folder, including CSVs in subfolders, becomes a separate deck
named after the file. Non-CSV files are ignored. If a file cannot be imported
(for example, because a deck with that name already exists), the app reports it
along with the successful imports. Folder selection requires browser support;
single-file import remains available otherwise.

**Example CSV format:**
```csv
word,definition
Laufen,To run
Gehen,To go
Sprechen,To speak
```

### Adding Cards
1. Select a deck from the main menu
2. Click **"✏️ Edit Deck"** button
3. Click **"➕ Add Card"**
4. Enter German word and English definition
5. Click **"Add Card"**

### Studying
1. Select a deck to study
2. Click on the card to flip and see the definition
3. Rate your knowledge (Unknown, Hard, Medium, Memorized, or Perfect)
4. The app automatically schedules the next review based on difficulty
5. Continue until all cards are mastered

### Viewing Progress
1. While studying, check the stats at the top
2. Click **"📊 View Stats"** to see detailed progress chart
3. Mastery percentage reflects overall learning progress

### Managing Decks
1. Click **"📚 Deck Manager"** from a folder or the home page
2. Move active decks between folders, reset cards, or archive decks
3. Archived decks and their progress remain in Deck Manager; use **Restore** to return one to study

## Color Scheme

The app uses a modern Material Design-inspired color palette:

- **Primary**: #4F46E5 (Indigo)
- **Secondary**: #06B6D4 (Cyan)
- **Success**: #10B981 (Green)
- **Danger**: #EF4444 (Red)
- **Warning**: #F59E0B (Amber)

## Troubleshooting

### "Failed to load decks" error
- Make sure the Flask backend is running on `http://localhost:5000`
- Check that CORS is enabled
- Open browser console (F12) for detailed error messages

### Cards not saving
- Ensure the SQLite database file has write permissions
- Check the backend console for database errors
- Try recreating the deck

### Performance issues
- For large decks (1000+ cards), consider using PostgreSQL instead of SQLite
- Clear browser cache (Ctrl+Shift+Delete)

## Future Enhancements

🔄 User authentication and sync across devices  
📱 Native mobile apps (React Native)  
🔊 Audio pronunciation guides  
🎯 Spaced repetition algorithms (Anki compatibility)  
📤 Import/Export decks (CSV, Anki format)  
🌐 Multi-language support  
☁️ Cloud backup and synchronization  

## License

Open source project. Use and modify freely for personal or educational purposes.

## Credits

Inspired by Anki, SuperMemo, and other spaced repetition learning tools.
Originally converted from PySide6 desktop application (January 2026).

---

**Happy Learning! 🎓**
