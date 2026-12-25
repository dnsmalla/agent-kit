# The checks this kit can run anywhere (CI also runs install and plugin tests that need a CI environment).
# LLM-IDE detects `make test` as the repository's test command, so its Loop and Factory steps that need tests can run.
.PHONY: test
test:
	bash scripts/validate.sh
	bash tests/app_forge_contract.sh
	bash tests/sync_agent_tools.sh
	bash tests/visual_verify.sh
	bash tests/load_memory_hook.sh
	bash tests/dead_code_refs.sh
	bash tests/dead_code_refs_cases.sh
