import unittest
from pathlib import Path


class WorkflowConfigTests(unittest.TestCase):
    def test_actions_configures_buffer_organization_and_drive_secret(self):
        workflow = (
            Path(__file__).parents[1] / ".github" / "workflows" / "pipeline.yml"
        ).read_text(encoding="utf-8")

        self.assertIn('buffer config set organizationId "$BUFFER_ORGANIZATION_ID"', workflow)
        self.assertIn("BUFFER_ORGANIZATION_ID: ${{ secrets.BUFFER_ORGANIZATION_ID }}", workflow)
        self.assertIn("GDRIVE_SERVICE_ACCOUNT_JSON: ${{ secrets.GDRIVE_SERVICE_ACCOUNT_JSON }}", workflow)
        self.assertIn("github.event_name != 'workflow_dispatch' || inputs.mode != 'dry-run'", workflow)

    def test_workflow_exposes_safe_dry_run_mode(self):
        workflow = (
            Path(__file__).parents[1] / ".github" / "workflows" / "pipeline.yml"
        ).read_text(encoding="utf-8")

        self.assertIn("          - dry-run", workflow)
        self.assertIn("          - validate-only", workflow)
        self.assertIn('MODE="${{ inputs.mode || \'all\' }}"', workflow)
        self.assertIn("vars.ENABLE_UNATTENDED_POSTING == 'true'", workflow)
        self.assertIn("if: always() && !cancelled()", workflow)


if __name__ == "__main__":
    unittest.main()
