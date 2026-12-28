# Copyright 2026 Domatix
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.addons.base.tests.common import BaseCommon
from odoo.addons.web_view_google_map.controllers.main import Main


class TestControllers(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.ICP = cls.env["ir.config_parameter"].sudo()
        cls.controller = Main()

    def _call_config(self):
        with patch(
            "odoo.addons.web_view_google_map.controllers.main.http"
        ) as mock_http:
            mock_http.request.env = self.env
            return self.controller.google_maps_config()

    def test_google_maps_config_defaults(self):
        result = self._call_config()
        self.assertEqual(
            result,
            {
                "api_key": "",
                "libraries": "geometry,places",
                "lang": "",
                "region": "",
            },
        )

    def test_google_maps_config_values(self):
        self.ICP.sudo().set_str("google.api_key_geocode", "test-api-key")
        self.ICP.sudo().set_str("google.maps_libraries", "places")
        self.ICP.sudo().set_str("google.lang_localization", "&language=es")
        self.ICP.sudo().set_str("google.region_localization", "&region=ES")
        result = self._call_config()
        self.assertEqual(
            result,
            {
                "api_key": "test-api-key",
                "libraries": "places",
                "lang": "&language=es",
                "region": "&region=ES",
            },
        )
