from __future__ import annotations

import sqlite3
from pathlib import Path


def create_database(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS atendimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_nome TEXT NOT NULL,
            data TEXT NOT NULL,
            status TEXT NOT NULL,
            defeito TEXT NOT NULL,
            descricao TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def insert_sample_data(db_path: Path) -> None:
    atendimentos = [
        ("João Silva", "2024-02-01", "Em andamento", "Falha na Válvula de Escape de Hélio", "Troca válvula"),
        ("Maria Oliveira", "2024-01-25", "Finalizado", "Relógio Parado", "Substituição da bateria"),
        ("Carlos Souza", "2024-01-30", "Aguardando peça", "Coroa Arranhada", "Pedido de nova coroa em andamento"),
        ("Ana Martins", "2024-02-02", "Cancelado", "Troca do ponteiro dos segundos", "Cliente desistiu do conserto"),
        ("Pedro Santos", "2024-02-03", "Finalizado", "Limpeza", "Limpeza especializada"),
    ]

    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    cursor.executemany(
        """
        INSERT INTO atendimentos (cliente_nome, data, status, defeito, descricao)
        VALUES (?, ?, ?, ?, ?)
        """,
        atendimentos,
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    backend_dir = Path(__file__).resolve().parents[2]  # backend/
    db_path = backend_dir / "atendimentos.db"
    create_database(db_path)
    insert_sample_data(db_path)
    print(f"Banco criado/seed OK em: {db_path}")