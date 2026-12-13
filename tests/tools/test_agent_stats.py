import json

import agent_stats


def test_score_et_comparaison(tmp_path):
    journal = tmp_path / "journal.jsonl"
    lignes = []
    for _ in range(5):
        lignes.append({"type": "tache", "agent": "dev-moteur", "version": "1", "essais": 2, "verdict": "approuve"})
        lignes.append({"type": "tache", "agent": "dev-moteur", "version": "2", "essais": 1, "verdict": "approuve"})
    lignes.append({"type": "defaut", "agent": "dev-moteur", "version": "1", "origine": "validation"})
    journal.write_text("\n".join(json.dumps(x) for x in lignes), encoding="utf-8")
    stats = agent_stats.agreger(agent_stats.lire_journal(journal))
    assert stats[("dev-moteur", "2")].score == 100
    assert stats[("dev-moteur", "1")].score == 0
    assert any("garder" in ligne for ligne in agent_stats.comparer_versions(stats))


def test_journal_vide(tmp_path):
    assert agent_stats.main(["--journal", str(tmp_path / "absent.jsonl")]) == 0
