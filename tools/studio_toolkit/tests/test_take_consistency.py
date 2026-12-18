import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.studio_toolkit.memory_db import MovieContinuityDB


class TakeConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.db = MovieContinuityDB(self.root / "movie_memory.db")
        with self.db._connect() as conn:
            conn.execute("INSERT INTO scenes(scene_id) VALUES ('SCENE_03B')")
            conn.execute("INSERT INTO shots(shot_id, scene_id) VALUES ('SCENE_03B_SHOT_01', 'SCENE_03B')")
        self.shot = "SCENE_03B_SHOT_01"

    def test_audio_slots_and_credit_rollups_share_canonical_selection(self):
        for lang, cue, path, status, credits, provider in [
            ("en", "", "assets/en1.wav", "locked", 10, "elevenlabs"),
            ("en", "", "assets/en2.wav", "approved", 20, "fish_audio"),
            ("ar", "", "assets/ar.wav", "approved", 7, "elevenlabs"),
            ("ar", "", "", "pending", 0, "human_mic"),
            ("", "click", "assets/click.wav", "locked", 3, "elevenlabs"),
            ("", "swipe", "assets/swipe.wav", "locked", 4, "elevenlabs"),
        ]:
            self.db.add_audio_take(self.shot, path, language=lang, cue_id=cue,
                                   stem_type="SFX" if cue else "DX", approval_status=status,
                                   credits=credits, provider=provider)
        data = self.db.query_dashboard()
        rows = data["audio_shots"]
        self.assertEqual(len({r["slot_key"] for r in rows}), 4)
        self.assertEqual(sum(r["is_canonical"] for r in rows), 4)
        english = [r for r in rows if r["language"] == "en"]
        self.assertEqual(next(r for r in english if r["is_canonical"])["take_number"], 1)
        with self.db._connect() as conn:
            sql_ids = {r["row_id"] for r in conn.execute("SELECT row_id FROM canonical_media_takes")}
        self.assertEqual(sql_ids, {r["id"] for r in rows if r["is_canonical"]})
        costs = data["credits_summary"]
        self.assertEqual(costs["total"], 44)
        self.assertEqual(costs["wasted"], 20)
        self.assertEqual(costs["regens"], 1)
        self.assertEqual(sum(p["wasted"] for p in costs["by_provider"]), costs["wasted"])
        self.assertEqual(sum(p["regens"] for p in costs["by_provider"]), costs["regens"])
        for provider in costs["by_provider"]:
            self.assertEqual(sum(m["wasted"] for m in provider["models"]), provider["wasted"])
            self.assertEqual(sum(m["regens"] for m in provider["models"]), provider["regens"])

    def test_empty_approved_media_is_not_canonical(self):
        self.db.add_audio_take(self.shot, "", approval_status="approved")
        data = self.db.query_dashboard()
        self.assertFalse(data["audio_shots"][0]["is_canonical"])

    def test_audio_upsert_updates_playability(self):
        with self.db._connect() as conn:
            row_id = self.db.upsert_audio_shot(conn, self.shot, language="EN")
            self.db.upsert_audio_shot(conn, self.shot, language="en", audio_path="assets/voice.wav")
            row = conn.execute("SELECT * FROM audio_shots WHERE id = ?", (row_id,)).fetchone()
        self.assertEqual(row["has_audio"], 1)
        self.assertEqual(row["language"], "en")

    def test_repair_normalizes_alias_without_changing_history_or_promoting_approvals(self):
        media = self.root / "assets/frame.jpeg"
        media.parent.mkdir()
        media.touch()
        with self.db._connect() as conn:
            self.db.upsert_image_shot(conn, self.shot, image_path="old_project/assets/frame.jpeg", approval_status="rejected")
            self.db.upsert_image_shot(conn, self.shot, take_number=2, image_path="assets/frame.jpeg", approval_status="approved")
            self.db.upsert_image_shot(conn, self.shot, take_number=3, image_path="assets/other.jpeg", approval_status="approved")
        dry = self.db.repair_db(dry_run=True)
        self.assertEqual(dry["paths_normalized"], 1)
        with self.db._connect() as conn:
            self.assertEqual(conn.execute("SELECT image_path FROM image_shots WHERE take_number=1").fetchone()[0], "old_project/assets/frame.jpeg")
        report = self.db.repair_db()
        self.assertTrue(Path(report["backup_path"]).exists())
        with self.db._connect() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM image_shots").fetchone()[0], 3)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM image_shots WHERE approval_status='approved'").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT image_path FROM image_shots WHERE take_number=1").fetchone()[0], "")
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
        self.assertEqual(self.db.repair_db(dry_run=True)["paths_normalized"], 0)

    def test_asset_summary_tracks_canonical_take_not_last_edit(self):
        with self.db._connect() as conn:
            conn.execute("INSERT INTO assets(asset_id,category) VALUES ('PROP_CUP','prop')")
            conn.execute("INSERT INTO asset_takes(asset_id,take_number,media_uri,approval_status) VALUES ('PROP_CUP',1,'assets/one.jpeg','locked')")
            conn.execute("INSERT INTO asset_takes(asset_id,take_number,media_uri,approval_status) VALUES ('PROP_CUP',2,'assets/two.jpeg','approved')")
        self.db.update_record("asset_take", "2", approval_status="approved")
        with self.db._connect() as conn:
            self.assertEqual(conn.execute("SELECT media_uri FROM assets").fetchone()[0], "assets/one.jpeg")
        self.db.update_record("asset", "PROP_CUP", approval_status="locked", media_uri="assets/two.jpeg")
        with self.db._connect() as conn:
            self.assertEqual(conn.execute("SELECT row_id FROM canonical_media_takes").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT media_uri FROM assets").fetchone()[0], "assets/two.jpeg")

    def test_duplicate_path_repair_preserves_creative_approvals(self):
        with self.db._connect() as conn:
            conn.execute("DROP INDEX idx_uq_image_path")
            for take in (1, 2):
                conn.execute(
                    "INSERT INTO image_shots(shot_id,take_number,image_path,approval_status) VALUES (?,?,?,?)",
                    (self.shot, take, "assets/shared.jpeg", "approved"),
                )
        report = self.db.repair_db()
        self.assertEqual(report["duplicate_paths_cleared"]["image_shots"], 1)
        with self.db._connect() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM image_shots WHERE approval_status='approved'").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT image_path FROM image_shots WHERE take_number=1").fetchone()[0], "")

    def test_repair_normalizes_only_unambiguous_registry_tags(self):
        with self.db._connect() as conn:
            conn.executemany(
                "INSERT INTO assets(asset_id,category,name,asset_tag) VALUES (?,?,?,?)",
                [("CHAR_TAFEEDA", "character", "Tafeeda", "@char_tafeeda"),
                 ("PROP_MUG", "prop", "Mug", "@prop_mug"),
                 ("PROP_MUG_OTHER", "prop", "Mug", "@prop_other")],
            )
            conn.execute(
                "UPDATE shots SET character_tags_json = ?, prop_tags_json = ? WHERE shot_id = ?",
                (json.dumps(["Tafeeda"]), json.dumps(["prop_mug", "Mug"]), self.shot),
            )
        dry = self.db.repair_db(dry_run=True)
        self.assertEqual(dry["asset_tags_normalized"], 2)
        self.assertEqual(dry["unresolved_asset_tags"][0]["reason"], "ambiguous")
        with self.db._connect() as conn:
            self.assertEqual(json.loads(conn.execute("SELECT character_tags_json FROM shots").fetchone()[0]), ["Tafeeda"])
        self.db.repair_db()
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM shots").fetchone()
            self.assertEqual(json.loads(row["character_tags_json"]), ["@char_tafeeda"])
            self.assertEqual(json.loads(row["prop_tags_json"]), ["@prop_mug", "Mug"])
            self.assertIn("@char_tafeeda", row["searchable_text"])
        self.assertEqual(self.db.repair_db(dry_run=True)["asset_tags_normalized"], 0)

    def test_frame_signal_note_lands_on_take_active_when_signal_was_sent(self):
        self.db.link_media(shot_id=self.shot, start_frame_uri="assets/f0.jpeg", start_prompt="take one prompt")
        sig = self.db.add_signal("shot", f"{self.shot}_frame_0", instruction="Remove the blue mug")
        self.db.link_media(shot_id=self.shot, start_frame_uri="assets/f0__take2.jpeg", start_prompt="take two prompt")
        out = self.db.delete_signal(sig["id"])
        self.assertTrue(out["review_note_saved"])
        with self.db._connect() as conn:
            rows = conn.execute(
                "SELECT take_number, prompt, review_note FROM image_shots WHERE shot_id = ? ORDER BY take_number",
                (self.shot,),
            ).fetchall()
        self.assertEqual([r["prompt"] for r in rows], ["take one prompt", "take two prompt"])
        self.assertEqual(rows[0]["review_note"], "[regenerate] Remove the blue mug")
        self.assertFalse(rows[1]["review_note"])

    def test_link_media_warns_when_take_has_no_prompt(self):
        out = self.db.link_media(shot_id=self.shot, start_frame_uri="assets/f0.jpeg", video_uri="assets/v.mp4")
        self.assertEqual(len(out["warnings"]), 2)
        out = self.db.link_media(shot_id=self.shot, video_uri="assets/v2.mp4", prompt="video prompt")
        self.assertNotIn("warnings", out)

    def test_usd_cost_tracking_and_rollups_for_google_tts(self):
        with self.db._connect() as conn:
            conn.execute("INSERT INTO assets(asset_id,category) VALUES ('VOICE_LEAD','voice')")
        self.db.link_media(
            asset_id="VOICE_LEAD",
            media_uri="assets/audio/auditions/lead_preview.wav",
            provider="google_tts",
            model="gemini-3.8-flash-tts",
            provider_handle="voice_abc123",
            credits=0,
            cost_usd=0.00225,
            prompt="Warm mature British narrator",
        )
        self.db.add_audio_take(
            self.shot, "assets/audio/dx_t1.wav", language="en", stem_type="DX",
            provider="google_tts", model="gemini-3.8-flash-tts",
            provider_handle="voice_abc123", credits=0, cost_usd=0.001125,
            metadata={"prompt_tokens": 50, "output_audio_tokens": 122},
            approval_status="rejected",
        )
        self.db.add_audio_take(
            self.shot, "assets/audio/dx_t2.wav", language="en", stem_type="DX",
            provider="google_tts", model="gemini-3.8-flash-tts",
            provider_handle="voice_abc123", credits=0, cost_usd=0.00135,
            metadata={"prompt_tokens": 50, "output_audio_tokens": 147},
            approval_status="locked",
        )
        data = self.db.query_dashboard()
        costs = data["credits_summary"]
        self.assertEqual(costs["total"], 0)
        self.assertAlmostEqual(costs["total_cost_usd"], 0.004725, places=6)
        self.assertAlmostEqual(costs["wasted_cost_usd"], 0.001125, places=6)
        self.assertAlmostEqual(costs["stages_cost_usd"]["stage2Plates"], 0.00225, places=6)
        self.assertAlmostEqual(costs["stages_cost_usd"]["stage5Audio"], 0.002475, places=6)
        gtts = next(p for p in costs["by_provider"] if p["provider"] == "google_tts")
        self.assertEqual(gtts["total"], 0)
        self.assertAlmostEqual(gtts["totalCostUsd"], 0.004725, places=6)
        self.assertAlmostEqual(gtts["effectiveCostUsd"], 0.0036, places=6)
        self.assertAlmostEqual(gtts["wastedCostUsd"], 0.001125, places=6)


if __name__ == "__main__":
    unittest.main()
