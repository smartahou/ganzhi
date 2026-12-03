# -*- coding: utf-8 -*-
import json
d=json.load(open("research/核心知识库_运气动态增补_20260616.json",encoding="utf-8"))
print("JSON OK rules",len(d["rules"]),"models",len(d["competing_models"]),"ce",len(d["counterexamples_vs_abstract_models"]))
