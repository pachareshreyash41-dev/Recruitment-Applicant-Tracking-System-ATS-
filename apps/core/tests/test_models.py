from datetime import timedelta
from unittest import mock

from django.db import models
from django.test import TestCase
from django.utils import timezone

from apps.core.models import BaseModel, SoftDeleteModel, TimeStampedModel


class Stamped(TimeStampedModel):
    name = models.CharField(max_length=50)

    class Meta(TimeStampedModel.Meta):
        app_label = "core"


class Trashable(SoftDeleteModel):
    name = models.CharField(max_length=50)

    class Meta:
        app_label = "core"


class Child(models.Model):
    parent = models.ForeignKey(Trashable, on_delete=models.CASCADE)

    class Meta:
        app_label = "core"


class Both(BaseModel):
    name = models.CharField(max_length=50)

    class Meta(BaseModel.Meta):
        app_label = "core"


def at(moment):
    """Make timezone.now() return *moment* (used by auto_now and soft delete)."""
    return mock.patch("django.utils.timezone.now", return_value=moment)


class TimeStampedModelTests(TestCase):
    def test_is_abstract(self):
        self.assertTrue(TimeStampedModel._meta.abstract)

    def test_timestamps_are_set_on_create(self):
        obj = Stamped.objects.create(name="a")
        self.assertIsNotNone(obj.created_at)
        self.assertIsNotNone(obj.updated_at)

    def test_save_refreshes_updated_at_only(self):
        obj = Stamped.objects.create(name="a")
        created = obj.created_at
        later = created + timedelta(hours=1)
        with at(later):
            obj.name = "b"
            obj.save()
        obj.refresh_from_db()
        self.assertEqual(obj.created_at, created)
        self.assertEqual(obj.updated_at, later)

    def test_save_with_update_fields_still_refreshes_updated_at(self):
        obj = Stamped.objects.create(name="a")
        later = obj.created_at + timedelta(hours=1)
        with at(later):
            obj.name = "b"
            obj.save(update_fields=["name"])
        obj.refresh_from_db()
        self.assertEqual(obj.name, "b")
        self.assertEqual(obj.updated_at, later)

    def test_empty_update_fields_saves_nothing(self):
        obj = Stamped.objects.create(name="a")
        original = obj.updated_at
        with at(original + timedelta(hours=1)):
            obj.name = "changed"
            obj.save(update_fields=[])
        obj.refresh_from_db()
        self.assertEqual(obj.name, "a")
        self.assertEqual(obj.updated_at, original)

    def test_latest_is_ordered_by_created_at(self):
        self.assertEqual(Stamped._meta.get_latest_by, "created_at")


class SoftDeleteModelTests(TestCase):
    def setUp(self):
        self.a = Trashable.objects.create(name="a")
        self.b = Trashable.objects.create(name="b")

    def test_is_abstract(self):
        self.assertTrue(SoftDeleteModel._meta.abstract)

    def test_default_manager_hides_deleted_rows(self):
        self.assertEqual(Trashable._default_manager.name, "objects")

    def test_delete_hides_the_row_but_keeps_it(self):
        result = self.a.delete()
        self.assertEqual(result, (1, {"core.Trashable": 1}))
        self.assertTrue(self.a.is_deleted)
        self.assertEqual(list(Trashable.objects.all()), [self.b])
        self.assertEqual(Trashable.all_objects.count(), 2)
        with self.assertRaises(Trashable.DoesNotExist):
            Trashable.objects.get(pk=self.a.pk)

    def test_deleting_twice_does_nothing_the_second_time(self):
        self.a.delete()
        first = self.a.deleted_at
        self.assertEqual(self.a.delete(), (0, {}))
        self.assertEqual(self.a.deleted_at, first)

    def test_restore(self):
        self.a.delete()
        self.a.restore()
        self.assertFalse(self.a.is_deleted)
        self.assertEqual(Trashable.objects.count(), 2)

    def test_restore_of_a_live_row_is_a_noop(self):
        self.a.restore()
        self.assertFalse(self.a.is_deleted)

    def test_hard_delete_removes_the_row(self):
        self.a.hard_delete()
        self.assertFalse(Trashable.all_objects.filter(pk=self.a.pk).exists())

    def test_foreign_keys_still_resolve_to_a_deleted_row(self):
        child = Child.objects.create(parent=self.a)
        self.a.delete()
        self.assertEqual(Child.objects.get(pk=child.pk).parent.pk, self.a.pk)

    def test_alive_and_dead(self):
        self.a.delete()
        self.assertEqual(list(Trashable.all_objects.alive()), [self.b])
        self.assertEqual(list(Trashable.all_objects.dead()), [self.a])

    def test_queryset_delete_is_a_soft_delete(self):
        result = Trashable.objects.filter(name="a").delete()
        self.assertEqual(result, (1, {"core.Trashable": 1}))
        self.assertEqual(Trashable.objects.count(), 1)
        self.assertEqual(Trashable.all_objects.count(), 2)

    def test_queryset_delete_keeps_the_original_deletion_time(self):
        long_ago = timezone.now() - timedelta(days=1)
        with at(long_ago):
            self.a.delete()
        result = Trashable.all_objects.all().delete()
        self.assertEqual(result[0], 1)  # only b was still alive
        self.a.refresh_from_db()
        self.assertEqual(self.a.deleted_at, long_ago)

    def test_manager_has_no_delete_all_shortcut(self):
        for name in ("delete", "hard_delete", "restore"):
            self.assertFalse(hasattr(Trashable.objects, name), name)

    def test_queryset_hard_delete(self):
        self.a.delete()
        Trashable.all_objects.dead().hard_delete()
        self.assertEqual(Trashable.all_objects.count(), 1)

    def test_queryset_restore(self):
        self.a.delete()
        restored = Trashable.all_objects.filter(pk=self.a.pk).restore()
        self.assertEqual(restored, 1)
        self.assertEqual(Trashable.objects.count(), 2)


class BaseModelTests(TestCase):
    def test_has_all_three_timestamps_and_both_managers(self):
        self.assertTrue(BaseModel._meta.abstract)
        names = {field.name for field in Both._meta.get_fields()}
        self.assertTrue({"created_at", "updated_at", "deleted_at"} <= names)
        obj = Both.objects.create(name="a")
        obj.delete()
        self.assertEqual(Both.objects.count(), 0)
        self.assertEqual(Both.all_objects.count(), 1)

    def test_deleting_bumps_updated_at(self):
        obj = Both.objects.create(name="a")
        later = obj.created_at + timedelta(hours=1)
        with at(later):
            obj.delete()
        obj = Both.all_objects.get(pk=obj.pk)
        self.assertEqual(obj.deleted_at, later)
        self.assertEqual(obj.updated_at, later)

    def test_queryset_delete_and_restore_bump_updated_at(self):
        obj = Both.objects.create(name="a")
        deleted_at = obj.created_at + timedelta(hours=1)
        restored_at = obj.created_at + timedelta(hours=2)
        with at(deleted_at):
            Both.objects.filter(pk=obj.pk).delete()
        self.assertEqual(Both.all_objects.get(pk=obj.pk).updated_at, deleted_at)
        with at(restored_at):
            Both.all_objects.filter(pk=obj.pk).restore()
        obj = Both.objects.get(pk=obj.pk)
        self.assertIsNone(obj.deleted_at)
        self.assertEqual(obj.updated_at, restored_at)