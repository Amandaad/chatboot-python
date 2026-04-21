#!/usr/bin/env python3
"""Sistema de chat inteligente com pandas.

Uso:
  python chatbot_pandas.py --csv dados.csv
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass
class ChatContext:
    df: pd.DataFrame | None = None
    source: str | None = None


class PandasChatBot:
    def __init__(self) -> None:
        self.ctx = ChatContext()

    def carregar_csv(self, caminho: str) -> str:
        path = Path(caminho)
        if not path.exists():
            return f"❌ Arquivo não encontrado: {caminho}"

        try:
            self.ctx.df = pd.read_csv(path)
            self.ctx.source = str(path)
            return (
                f"✅ CSV carregado com sucesso: {path.name}\n"
                f"Linhas: {len(self.ctx.df)} | Colunas: {len(self.ctx.df.columns)}"
            )
        except Exception as exc:  # pragma: no cover
            return f"❌ Erro ao carregar CSV: {exc}"

    def _checar_df(self) -> str | None:
        if self.ctx.df is None:
            return "⚠️ Nenhum dataset carregado. Use: carregar <arquivo.csv>"
        return None

    def responder(self, mensagem: str) -> str:
        texto = mensagem.strip()
        if not texto:
            return "Digite um comando. Exemplos: resumo, colunas, media <coluna>, filtrar <coluna> <valor>"

        if texto.lower() in {"sair", "exit", "quit"}:
            return "__SAIR__"

        match_carregar = re.match(r"^carregar\s+(.+)$", texto, flags=re.IGNORECASE)
        if match_carregar:
            return self.carregar_csv(match_carregar.group(1).strip())

        aviso = self._checar_df()
        if aviso:
            return aviso

        assert self.ctx.df is not None
        df = self.ctx.df

        if re.fullmatch(r"resumo|sumario|summary", texto, flags=re.IGNORECASE):
            resumo = df.describe(include="all", datetime_is_numeric=True).transpose().fillna("")
            return f"📊 Resumo estatístico:\n{resumo.to_string(max_rows=12)}"

        if re.fullmatch(r"colunas|columns", texto, flags=re.IGNORECASE):
            cols = "\n".join(f"- {c}" for c in df.columns)
            return f"🧱 Colunas disponíveis:\n{cols}"

        match_media = re.match(r"^m[eé]dia\s+(.+)$", texto, flags=re.IGNORECASE)
        if match_media:
            col = match_media.group(1).strip()
            if col not in df.columns:
                return f"❌ Coluna '{col}' não encontrada."
            if not pd.api.types.is_numeric_dtype(df[col]):
                return f"❌ A coluna '{col}' não é numérica."
            return f"📈 Média de {col}: {df[col].mean():.4f}"

        match_top = re.match(r"^top\s+(\d+)$", texto, flags=re.IGNORECASE)
        if match_top:
            n = int(match_top.group(1))
            return f"🔝 Primeiras {n} linhas:\n{df.head(n).to_string(index=False)}"

        match_filtrar = re.match(r"^filtrar\s+(\S+)\s+(.+)$", texto, flags=re.IGNORECASE)
        if match_filtrar:
            col, valor = match_filtrar.groups()
            if col not in df.columns:
                return f"❌ Coluna '{col}' não encontrada."
            serie = df[col].astype(str).str.lower()
            filtrado = df[serie == valor.lower()]
            if filtrado.empty:
                return "ℹ️ Nenhuma linha encontrada para esse filtro."
            return f"🔎 Resultado ({len(filtrado)} linhas):\n{filtrado.head(20).to_string(index=False)}"

        return (
            "🤖 Não entendi. Tente um dos comandos:\n"
            "- carregar <arquivo.csv>\n"
            "- resumo\n"
            "- colunas\n"
            "- média <coluna>\n"
            "- top <n>\n"
            "- filtrar <coluna> <valor>\n"
            "- sair"
        )


def run_chat(csv: str | None = None) -> None:
    bot = PandasChatBot()
    print("🧠 Pandas Chat Boot Inteligente")
    print("Digite 'sair' para encerrar.")

    if csv:
        print(bot.carregar_csv(csv))

    while True:
        try:
            user = input("\nVocê> ")
        except EOFError:
            print("\nAté logo!")
            break

        resposta = bot.responder(user)
        if resposta == "__SAIR__":
            print("Bot> Até logo!")
            break
        print(f"Bot> {resposta}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Chatbot inteligente com pandas")
    parser.add_argument("--csv", help="Caminho para CSV inicial", default=None)
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    run_chat(args.csv)
