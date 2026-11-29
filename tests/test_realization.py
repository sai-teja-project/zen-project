import asyncio
from types import SimpleNamespace

from zen.simulation.realization import SkillLibrary, realize_agent, menu_text


class Fake:
    def __init__(self, text): self.text = text
    async def complete(self, req): return SimpleNamespace(text=self.text, model="fake")


def test_agent_realization_never_drops_numbers():
    draft = "जी, आपकी गाड़ी की सर्विस का कुल खर्च 4500 रुपये होगा और यह कल शाम 5 बजे तक तैयार हो जाएगी, क्या मैं बुकिंग कर दूँ?"
    out, info = asyncio.run(realize_agent(Fake("जी, कुल खर्च होगा, कल तक तैयार। बुक कर दूँ?"), language="hi-IN", customer_line="", draft=draft, ref="t"))
    assert out == draft and info["unchanged"].startswith("realization dropped")


def test_agent_realization_keeps_end_call():
    draft = "ठीक है जी, आपकी बुकिंग 12 तारीख की हो गई है, आपको SMS भी आ जाएगा, बहुत बहुत धन्यवाद आपका दिन शुभ हो <end_call/>"
    out, _ = asyncio.run(realize_agent(Fake("ठीक है जी, बुकिंग 12 तारीख की हो गई। धन्यवाद!"), language="hi-IN", customer_line="", draft=draft, ref="t"))
    assert out.endswith("<end_call/>")


def test_skill_library_menu_and_retrieval():
    lib = SkillLibrary(examples="/nonexistent")
    assert "affirm" in menu_text(lib, "yes_no_question")
    s, ex = lib.retrieve("yes_no_question", "affirm")
    assert s["id"] == "C.yes_no_question.affirm" and ex == []
