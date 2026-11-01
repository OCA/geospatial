from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestGeoVectorLayer(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.layer_model = cls.env["geoengine.vector.layer"]
        cls.partner_model = cls.env["ir.model"]._get("res.partner")
        cls.number_field = cls.env["ir.model.fields"]._get("res.partner", "color")
        cls.char_field = cls.env["ir.model.fields"]._get("res.partner", "name")

    def test_model_view_id_without_geoengine_view(self):
        layer = self.layer_model.new({"model_id": self.partner_model.id})
        self.assertFalse(layer.model_view_id)

    def test_custom_classification_rejects_numeric_field(self):
        layer = self.layer_model.new(
            {"classification": "custom", "attribute_field_id": self.number_field.id}
        )
        with self.assertRaises(ValidationError):
            layer._check_custom_classification()

    def test_custom_classification_accepts_char_field(self):
        layer = self.layer_model.new(
            {"classification": "custom", "attribute_field_id": self.char_field.id}
        )
        layer._check_custom_classification()

    def test_set_field_real_name(self):
        field = self.number_field
        expected = (field.id, "color", field.display_name)
        partner_model = self.env["res.partner"]
        self.assertEqual(
            partner_model.set_field_real_name([field.id, field.display_name]),
            expected,
        )
        self.assertEqual(
            partner_model.set_field_real_name(
                {"id": field.id, "display_name": field.display_name}
            ),
            expected,
        )
        self.assertFalse(partner_model.set_field_real_name(False))
