# Workflow graph

Generated from the LangGraph workflow with `build_workflow(...).get_graph().draw_mermaid()`. GitHub renders this diagram.

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	parse(parse)
	rules(rules)
	llm_skills(llm_skills)
	guardrails(guardrails)
	route(route)
	report(report)
	__end__([<p>__end__</p>]):::last
	__start__ --> parse;
	guardrails --> route;
	llm_skills --> guardrails;
	parse -.-> __end__;
	parse -.-> llm_skills;
	parse -.-> rules;
	route --> report;
	rules --> guardrails;
	report --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```
