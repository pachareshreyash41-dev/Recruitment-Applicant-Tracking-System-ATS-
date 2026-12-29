from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.db import models
from django.shortcuts import resolve_url
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings

from apps.core.models import SoftDeleteModel
from apps.core.utils import (
    UploadTo,
    absolute_url,
    display_name,
    generate_reference_code,
    get_model_count,
    get_safe_next_url,
    initials,
    model_has_field,
    safe_percentage,
    unique_slugify,
    user_identity_kwargs,
)


class Article(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=20, unique=True)

    class Meta:
        app_label = "core"


class SoftArticle(SoftDeleteModel):
    slug = models.SlugField(max_length=20, unique=True)

    class Meta:
        app_label = "core"


class ReferenceCodeTests(SimpleTestCase):
    def test_prefix_and_alphabet(self):
        code = generate_reference_code("APP", 8)
        self.assertRegex(code, r"^APP-[A-HJKMNP-Z2-9]{8}$")

    def test_without_prefix(self):
        self.assertRegex(generate_reference_code(length=6), r"^[A-HJKMNP-Z2-9]{6}$")

    def test_codes_differ(self):
        self.assertNotEqual(generate_reference_code(), generate_reference_code())


class UniqueSlugifyTests(TestCase):
    def test_free_slug_is_used_as_is(self):
        self.assertEqual(unique_slugify(Article(), "Senior Python Dev"), "senior-python-dev")

    def test_counter_is_added_when_taken(self):
        Article.objects.create(title="Hello", slug="hello")
        self.assertEqual(unique_slugify(Article(), "Hello"), "hello-2")
        Article.objects.create(title="Hello", slug="hello-2")
        self.assertEqual(unique_slugify(Article(), "Hello"), "hello-3")

    def test_the_row_itself_does_not_count_as_taken(self):
        article = Article.objects.create(title="Hello", slug="hello")
        self.assertEqual(unique_slugify(article, "Hello"), "hello")

    def test_result_fits_max_length_of_the_field(self):
        Article.objects.create(title="x", slug="a" * 20)
        slug = unique_slugify(Article(), "a" * 30)
        self.assertEqual(slug, "a" * 18 + "-2")
        self.assertEqual(len(slug), 20)

    def test_fallback_when_nothing_is_left_after_slugifying(self):
        self.assertEqual(unique_slugify(Article(), "!!!"), "item")

    def test_soft_deleted_rows_still_hold_their_slug(self):
        SoftArticle.objects.create(slug="hello").delete()
        self.assertFalse(SoftArticle.objects.filter(slug="hello").exists())
        self.assertEqual(unique_slugify(SoftArticle(), "Hello"), "hello-2")


@override_settings(SITE_URL="https://ats.example.com")
class AbsoluteUrlTests(SimpleTestCase):
    def test_path(self):
        self.assertEqual(absolute_url("/jobs/"), "https://ats.example.com/jobs/")

    def test_url_name(self):
        self.assertEqual(absolute_url("core:dashboard"), "https://ats.example.com/")


class SafeNextUrlTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_local_path_is_accepted(self):
        request = self.factory.get("/login/", {"next": "/jobs/5/"})
        self.assertEqual(get_safe_next_url(request), "/jobs/5/")

    def test_next_from_post_is_accepted(self):
        request = self.factory.post("/login/", {"next": "/jobs/"})
        self.assertEqual(get_safe_next_url(request), "/jobs/")

    def test_same_host_absolute_url_is_accepted(self):
        request = self.factory.get("/login/", {"next": "http://testserver/jobs/"})
        self.assertEqual(get_safe_next_url(request), "http://testserver/jobs/")

    def test_other_sites_fall_back_to_the_default(self):
        for bad in ("https://evil.example/", "//evil.example/", "javascript:alert(1)"):
            request = self.factory.get("/login/", {"next": bad})
            self.assertEqual(get_safe_next_url(request), "/", bad)

    def test_missing_next_uses_the_default(self):
        request = self.factory.get("/login/")
        self.assertEqual(get_safe_next_url(request), resolve_url("core:dashboard"))


class DisplayNameTests(SimpleTestCase):
    def make(self, full_name, username="jane@example.com"):
        return SimpleNamespace(
            is_authenticated=True,
            get_full_name=lambda: full_name,
            get_username=lambda: username,
        )

    def test_full_name_wins(self):
        self.assertEqual(display_name(self.make(" Jane Doe ")), "Jane Doe")

    def test_falls_back_to_the_login(self):
        self.assertEqual(display_name(self.make("  ")), "jane@example.com")

    def test_user_without_get_full_name(self):
        user = SimpleNamespace(is_authenticated=True, get_username=lambda: "jane")
        self.assertEqual(display_name(user), "jane")

    def test_anonymous_and_none(self):
        self.assertEqual(display_name(SimpleNamespace(is_authenticated=False)), "")
        self.assertEqual(display_name(None), "")


class InitialsTests(SimpleTestCase):
    def test_cases(self):
        self.assertEqual(initials("Jane Doe"), "JD")
        self.assertEqual(initials("Jane Mary Doe"), "JM")
        self.assertEqual(initials("jane.doe@example.com"), "JD")
        self.assertEqual(initials("admin@example.com"), "A")
        self.assertEqual(initials("Jane Doe", max_chars=1), "J")
        self.assertEqual(initials(""), "?")
        self.assertEqual(initials(None), "?")


class SafePercentageTests(SimpleTestCase):
    def test_cases(self):
        self.assertEqual(safe_percentage(1, 3), 33.3)
        self.assertEqual(safe_percentage(1, 3, ndigits=0), 33.0)
        self.assertEqual(safe_percentage(0, 0), 0.0)
        self.assertEqual(safe_percentage(5, 0), 0.0)


class ModelHelperTests(TestCase):
    def test_model_has_field(self):
        self.assertTrue(model_has_field(Article, "slug"))
        self.assertFalse(model_has_field(Article, "nope"))

    def test_get_model_count(self):
        self.assertEqual(get_model_count("core", "Article"), 0)
        Article.objects.create(title="a", slug="a")
        self.assertEqual(get_model_count("core", "Article"), 1)

    def test_get_model_count_for_missing_models_is_none(self):
        self.assertIsNone(get_model_count("core", "DoesNotExist"))
        self.assertIsNone(get_model_count("no_such_app", "Thing"))


class UserIdentityKwargsTests(TestCase):
    def test_uses_the_login_field_of_the_user_model(self):
        user_model = get_user_model()
        kwargs = user_identity_kwargs("jane.doe@example.com")
        login = kwargs[user_model.USERNAME_FIELD]
        if user_model.USERNAME_FIELD == user_model.get_email_field_name():
            self.assertEqual(login, "jane.doe@example.com")
        else:
            self.assertEqual(login, "jane.doe")

    def test_the_kwargs_create_a_user(self):
        user = get_user_model()._default_manager.create_user(
            password="x", **user_identity_kwargs("jane@example.com")
        )
        self.assertTrue(user.pk)


class UploadToTests(SimpleTestCase):
    def test_path_layout(self):
        path = UploadTo("resumes/")(None, "Jane Doe CV final.PDF")
        self.assertRegex(path, r"^resumes/\d{4}/\d{2}/[0-9a-f]{32}\.pdf$")

    def test_original_name_is_not_kept(self):
        self.assertNotIn("Jane", UploadTo("resumes")(None, "Jane.pdf"))

    def test_odd_or_missing_extensions(self):
        self.assertTrue(UploadTo("x")(None, "a.p!d@f").endswith(".pdf"))
        self.assertRegex(UploadTo("x")(None, "noextension"), r"[0-9a-f]{32}$")

    def test_names_are_unique(self):
        upload_to = UploadTo("resumes")
        self.assertNotEqual(upload_to(None, "a.pdf"), upload_to(None, "a.pdf"))

    def test_can_be_stored_in_migrations(self):
        path, args, kwargs = UploadTo("resumes").deconstruct()
        self.assertEqual(path, "apps.core.utils.UploadTo")
        self.assertEqual((args, kwargs), (("resumes",), {}))
        self.assertEqual(UploadTo("resumes"), UploadTo("resumes"))
        self.assertNotEqual(UploadTo("resumes"), UploadTo("avatars"))