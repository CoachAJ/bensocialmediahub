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
        self.assertIn("GDRIVE_ARTICLE_INBOX_FOLDER_ID: ${{ secrets.GDRIVE_ARTICLE_INBOX_FOLDER_ID }}", workflow)
        self.assertIn("inputs.mode != 'validate-intake'", workflow)

    def test_workflow_exposes_safe_dry_run_mode(self):
        workflow = (
            Path(__file__).parents[1] / ".github" / "workflows" / "pipeline.yml"
        ).read_text(encoding="utf-8")

        self.assertIn("          - dry-run", workflow)
        self.assertIn("          - validate-only", workflow)
        self.assertIn("          - validate-intake", workflow)
        self.assertIn("          - pilot", workflow)
        self.assertIn("pilot_channel_name:", workflow)
        self.assertIn("pilot_approved:", workflow)
        self.assertIn("PILOT_TEXT: ${{ inputs.pilot_text }}", workflow)
        self.assertIn("PILOT_CHANNEL_NAME: ${{ inputs.pilot_channel_name }}", workflow)
        self.assertIn("        default: 'validate-only'", workflow)
        self.assertIn('MODE="${{ inputs.mode || \'validate-only\' }}"', workflow)
        self.assertIn("vars.ENABLE_UNATTENDED_POSTING == 'true'", workflow)
        self.assertIn("if: always() && !cancelled()", workflow)
        self.assertIn("cancel-in-progress: false", workflow)


if __name__ == "__main__":
    unittest.main()
