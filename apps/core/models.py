"""
Abstract base models for the other apps. Nothing here creates a table, which
is why core has no migrations.

    class Job(BaseModel):          # timestamps + soft delete
        title = models.CharField(max_length=200)

    class Skill(TimeStampedModel): # timestamps only
        name = models.CharField(max_length=80)

Soft delete notes:
- ``Job.objects`` hides deleted rows; ``Job.all_objects`` shows everything.
  ``get_object_or_404`` and generic views use ``objects``, so deleted rows
  look "not found" to them.
- Foreign keys still resolve to a soft-deleted row (``application.job`` keeps
  working), because Django follows them with an unfiltered manager.
- Deleting does not cascade. Soft-deleting a Job leaves its Applications
  alone; hide or delete them yourself if that is what you want.
- A soft-deleted row still occupies unique values. Make unique constraints
  conditional so a deleted candidate's email can be used again:

      models.UniqueConstraint(
          fields=["email"],
          condition=models.Q(deleted_at__isnull=True),
          name="unique_alive_candidate_email",
      )
"""

from django.core.exceptions import FieldDoesNotExist
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Adds created_at and updated_at.

    ``updated_at`` is refreshed by save(), including save(update_fields=[...]).
    QuerySet.update() and bulk_update() do not touch it (a Django limitation).
    """

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        get_latest_by = "created_at"

    def save(self, *args, **kwargs):
        update_fields = kwargs.get("update_fields")
        # An empty list means "save nothing" in Django, so leave it alone.
        if update_fields:
            kwargs["update_fields"] = {*update_fields, "updated_at"}
        super().save(*args, **kwargs)


class SoftDeleteQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(deleted_at__isnull=True)

    def dead(self):
        return self.filter(deleted_at__isnull=False)

    def _has_updated_at(self):
        try:
            self.model._meta.get_field("updated_at")
        except FieldDoesNotExist:
            return False
        return True

    def delete(self):
        """Soft delete every live row in the queryset."""
        now = timezone.now()
        values = {"deleted_at": now}
        if self._has_updated_at():
            values["updated_at"] = now
        count = self.alive().update(**values)
        return count, {self.model._meta.label: count}

    # Same flags Django puts on QuerySet.delete: keeps Model.objects.delete()
    # from existing, so "delete everything" needs an explicit .all().
    delete.alters_data = True
    delete.queryset_only = True

    def hard_delete(self):
        """Really remove the rows from the database."""
        return super().delete()

    hard_delete.alters_data = True
    hard_delete.queryset_only = True

    def restore(self):
        """Undelete the soft-deleted rows in the queryset."""
        values = {"deleted_at": None}
        if self._has_updated_at():
            values["updated_at"] = timezone.now()
        return self.dead().update(**values)

    restore.alters_data = True
    restore.queryset_only = True


class SoftDeleteManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    """Default manager: soft-deleted rows are hidden."""

    def get_queryset(self):
        return super().get_queryset().alive()


class AllObjectsManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    """Sees every row, deleted or not."""


class SoftDeleteModel(models.Model):
    """delete() hides the row (sets deleted_at) instead of removing it."""

    deleted_at = models.DateTimeField(
        null=True, blank=True, editable=False, db_index=True
    )

    # The first manager is the default one, so it must be the filtered one.
    objects = SoftDeleteManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    def delete(self, using=None, keep_parents=False):
        if self.deleted_at is not None:
            return 0, {}
        self.deleted_at = timezone.now()
        self.save(using=using, update_fields=["deleted_at"])
        return 1, {self._meta.label: 1}

    delete.alters_data = True

    def hard_delete(self, using=None, keep_parents=False):
        """Really remove the row (and cascade like a normal delete)."""
        return super().delete(using=using, keep_parents=keep_parents)

    hard_delete.alters_data = True

    def restore(self):
        if self.deleted_at is None:
            return
        self.deleted_at = None
        self.save(update_fields=["deleted_at"])

    restore.alters_data = True


class BaseModel(TimeStampedModel, SoftDeleteModel):
    """Timestamps and soft delete together. Inherit from this by default."""

    class Meta(TimeStampedModel.Meta):
        abstract = True