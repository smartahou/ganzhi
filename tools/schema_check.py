# -*- coding: utf-8 -*-
"""Draft-07 JSON Schema 校验器（零依赖、纯 Python 实现）。

环境无网络，无法安装 jsonschema 库，故实现本文件所需的 Draft-07 关键字子集：
  $ref(#/definitions/..), type(单值/数组), enum, const, pattern, required,
  properties, additionalProperties(bool/schema), items, minItems, oneOf,
  minimum, maximum, description(忽略), title(忽略)。

用法:
  python tools/schema_check.py schema.json events.sample.json
退出码: 0=通过, 1=存在错误。
"""
import json
import re
import sys

TYPE_MAP = {
    "object": dict, "array": list, "string": str, "boolean": bool,
    "null": type(None),
}


def _is_type(val, t):
    if t == "integer":
        # bool 是 int 子类，需排除
        return isinstance(val, int) and not isinstance(val, bool)
    if t == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if t == "boolean":
        return isinstance(val, bool)
    if t == "null":
        return val is None
    return isinstance(val, TYPE_MAP[t])


def _resolve(root, ref):
    assert ref.startswith("#/"), "仅支持本地 $ref: %s" % ref
    node = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def validate(instance, schema, root, path, errors):
    if schema is True or schema == {}:
        return

    if "$ref" in schema:
        return validate(instance, _resolve(root, schema["$ref"]), root, path, errors)

    # type
    if "type" in schema:
        types = schema["type"]
        if isinstance(types, str):
            types = [types]
        if not any(_is_type(instance, t) for t in types):
            errors.append("%s: 类型错误，期望 %s，实为 %s(%r)" %
                          (path or "<root>", "/".join(types), type(instance).__name__, instance))
            return  # 类型已错，后续校验意义有限

    # enum
    if "enum" in schema and instance not in schema["enum"]:
        errors.append("%s: 取值 %r 不在枚举 %r 中" % (path or "<root>", instance, schema["enum"]))

    # const
    if "const" in schema and instance != schema["const"]:
        errors.append("%s: 取值 %r != const %r" % (path or "<root>", instance, schema["const"]))

    # 数值范围
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append("%s: %r < minimum %r" % (path or "<root>", instance, schema["minimum"]))
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append("%s: %r > maximum %r" % (path or "<root>", instance, schema["maximum"]))

    # 字符串 pattern
    if isinstance(instance, str) and "pattern" in schema:
        if re.search(schema["pattern"], instance) is None:
            errors.append("%s: 字符串 %r 不匹配 pattern %r" % (path or "<root>", instance, schema["pattern"]))

    # oneOf
    if "oneOf" in schema:
        matched = 0
        for sub in schema["oneOf"]:
            sub_errors = []
            validate(instance, sub, root, path, sub_errors)
            if not sub_errors:
                matched += 1
        if matched != 1:
            errors.append("%s: oneOf 命中 %d 个分支（应恰好 1 个）" % (path or "<root>", matched))

    # object
    if isinstance(instance, dict):
        for req in schema.get("required", []):
            if req not in instance:
                errors.append("%s: 缺少必需字段 %r" % (path or "<root>", req))
        props = schema.get("properties", {})
        for k, v in instance.items():
            if k in props:
                validate(v, props[k], root, (path + "." + k if path else k), errors)
            else:
                ap = schema.get("additionalProperties", True)
                if ap is False:
                    errors.append("%s: 不允许的额外字段 %r" % (path or "<root>", k))
                elif isinstance(ap, dict):
                    validate(v, ap, root, (path + "." + k if path else k), errors)

    # array
    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append("%s: 数组长度 %d < minItems %d" % (path or "<root>", len(instance), schema["minItems"]))
        if "items" in schema:
            for i, item in enumerate(instance):
                validate(item, schema["items"], root, "%s[%d]" % (path or "", i), errors)


def main():
    schema_path = sys.argv[1] if len(sys.argv) > 1 else "schema.json"
    data_path = sys.argv[2] if len(sys.argv) > 2 else "events.sample.json"
    with open(schema_path, encoding="utf-8") as f:
        schema = json.load(f)
    with open(data_path, encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    validate(data, schema, schema, "", errors)

    # 按事件归类统计
    ev_ids = set()
    for msg in errors:
        m = re.search(r"events\[(\d+)\]", msg)
        if m:
            idx = int(m.group(1))
            try:
                ev_ids.add(data["events"][idx]["id"])
            except Exception:
                pass

    print("== Draft-07 JSON Schema 校验 ==")
    print("文件: %s" % data_path)
    print("错误总数: %d，涉及事件条数: %d" % (len(errors), len(ev_ids)))
    if ev_ids:
        print("涉及事件: " + ", ".join(sorted(ev_ids)))
    for msg in errors[:200]:
        print("  - " + msg)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
