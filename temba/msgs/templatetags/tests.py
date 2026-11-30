from django.template import Context, Template

from temba.tests import TembaTest

from .sms import attachment_button


class TestSMSTagLibrary(TembaTest):
    def test_attachment_button(self):
        # complete attachment with subtype and extension
        self.assertEqual(
            {
                "content_type": "image/jpeg",
                "category": "image",
                "preview": "JPEG",
                "url": "https://example.com/test.jpg",
                "is_playable": False,
                "thumb": None,
            },
            attachment_button("image/jpeg:https://example.com/test.jpg"),
        )

        # now with thumbnail
        self.assertEqual(
            {
                "content_type": "image/jpeg",
                "category": "image",
                "preview": "JPEG",
                "url": "https://example.com/test.jpg",
                "is_playable": False,
                "thumb": "https://example.com/test.jpg",
            },
            attachment_button("image/jpeg:https://example.com/test.jpg", True),
        )

        # missing extension and thus no subtype
        self.assertEqual(
            {
                "content_type": "image",
                "category": "image",
                "preview": "IMAGE",
                "url": "https://example.com/test.aspx",
                "is_playable": False,
                "thumb": None,
            },
            attachment_button("image:https://example.com/test.aspx"),
        )

        # ogg file with wrong content type
        self.assertEqual(
            {
                "content_type": "audio/ogg",
                "category": "audio",
                "preview": "OGG",
                "url": "https://example.com/test.ogg",
                "is_playable": True,
                "thumb": None,
            },
            attachment_button("application/octet-stream:https://example.com/test.ogg"),
        )

        # geo coordinates
        self.assertEqual(
            {
                "content_type": "geo",
                "category": "geo",
                "preview": "-35.998287,26.478109",
                "url": "http://www.openstreetmap.org/?mlat=-35.998287&mlon=26.478109#map=18/-35.998287/26.478109",
                "is_playable": False,
                "thumb": None,
            },
            attachment_button("geo:-35.998287,26.478109"),
        )

        # quotes, angle brackets and spaces in URLs are percent-encoded so they can't break out of the HTML or
        # JS string contexts the URL is rendered into
        self.assertEqual(
            {
                "content_type": "image/jpeg",
                "category": "image",
                "preview": "JPEG",
                "url": "https://example.com/x%22%20onerror=%22alert(1)%3C%3E%27.jpg",
                "is_playable": False,
                "thumb": None,
            },
            attachment_button('image/jpeg:https://example.com/x" onerror="alert(1)<>\'.jpg'),
        )

        # urls with non-http schemes are discarded entirely
        self.assertEqual(
            {
                "content_type": "image/jpeg",
                "category": "image",
                "preview": "JPEG",
                "url": "#",
                "is_playable": False,
                "thumb": "#",
            },
            attachment_button("image/jpeg:javascript:alert(1)", True),
        )

        context = Context(attachment_button("image/jpeg:https://example.com/test.jpg"))
        template = Template("""{% load sms %}{% attachment_button "image/jpeg:https://example.com/test.jpg" %}""")

        rendered = template.render(context)
        self.assertIn("attachment", rendered)
        self.assertIn("src='https://example.com/test.jpg'", rendered)
