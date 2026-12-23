Changes
=======

Unreleased
----------

* Added ``add_valid_class`` template filter and ``WIDGET_VALID_CLASS`` context
  variable for ``{% render_field %}`` to add CSS classes to bound valid fields
  (#126).

1.7.0 (2026-12-20)
------------------

* ``render_field`` accepts every value that the Django template language
  does: quotes inside a quoted value (#160), filters with a quoted argument
  such as ``value=day|date:"Y-m-d"`` (#99) and translated strings such as
  ``placeholder=_("Name")`` (#23).
  [Fire162]
* ``render_field`` renders an attribute that is ``True`` without a value and
  leaves out an attribute that is ``False``, so ``checked=False`` no longer
  renders ``checked="False"`` (#104). Quoted values such as ``"False"`` are
  rendered as before.
  [juneja-varun]
* Changing the input type with ``render_field`` or ``attr`` no longer changes
  the type in later renderings of the same field (#41).
* A field that was changed with a filter keeps the change when it is rendered
  more than once, for example when it is passed to an included template that
  another tool renders first (#48).
* The hidden input of a field with ``show_hidden_initial`` is rendered as it
  is. With chained filters it could get the attributes of the field, such as
  the same ``id``.
* Filters on one choice of a field, such as a radio button, no longer change
  the choice in later renderings, and ``attr:"type:..."`` replaces its type
  instead of adding a second ``type`` attribute.
* ``remove_attr`` removes the ``required`` attribute that Django adds to
  required fields (#105), and it works on one choice of a field.

Changes that can need a template update:

* ``remove_attr`` no longer deletes the attribute from the widget of the form.
  It is removed from the field that the filter returns, as with the other
  filters; a later ``{{ form.field }}`` renders the attribute again.
* ``render_field`` raises ``TemplateSyntaxError`` for text after the closing
  quote of a value, such as ``title="a"b``. It was silently dropped.
* ``render_field`` with an unquoted ``True`` or ``False``, or a variable that
  is one, used to render ``attr="True"`` and ``attr="False"``. Quote the value
  to keep that.

1.6.0 (2026-11-21)
------------------

* Add Django 6.1 support
* Switched to trusted publisher release process with Django Commons
* Switch from Jazzband org to Django Commons
* Drop support for Django 4.2, 5.0 and 5.1
* Drop support for Python 3.9, 3.10 and PyPy 3.10
* Add Django 6.0 support
* Add Python 3.14 support
* Add Python 3.15 support
* Raise ``TemplateSyntaxError`` when ``render_field`` has no field argument (#175)

1.5.1 (2025-04-25)
------------------

* Drop support for Django 4.1
* Drop support for Python 3.8
* Add Django 5.0 support
* Add Django 5.1 support
* Add Python 3.12 support
* Add Python 3.13 support
* Add PyPy 3.11 support
* See GitHub releases for further release notes: https://github.com/django-commons/django-widget-tweaks/releases

1.5.0 (2023-08-25)
------------------

* Add Django 4.2 support.
* Add Django 4.1 support.
* Drop Django 4.0 support.
* Drop Django 2.2 support.
* Add Python 3.11 support.
* Drop Python 3.7 support.


1.4.12 (2022-01-13)
-------------------

* Set minimum required Python version to 3.7.
* Add better documentation syntax highlighting.
* Adjust build settings and stop building deprecated universal Python 2 wheels.


1.4.11 (2022-01-08)
-------------------

* Add support for Django 4.0
* Drop support for Django 3.0 and 3.1
* Add support for Python 3.10
* Drop support for Python 3.6


1.4.9 (2021-09-02)
------------------

* Add support for Django 3.2
* Move to GitHub Actions.
* Drop support for Django 1.11.
* Add support for Python 3.9.


1.4.8 (2020-03-12)
------------------

* Fix Release version


1.4.7 (2020-03-10)
------------------

* Fix Travis deployment to Jazzband site


1.4.6 (2020-03-09)
------------------

* Feature remove attribute from field
* Added documentation for remove_attr feature
* Reformat code with black for PEP8 compatibility
* More consistent tox configuration
* adding a new templatetag, unittest and documentation
* Deprecate Python 2.7 support
* Use automatic formatting for all files


1.4.5 (2019-06-08)
------------------

* Fix rST formatting errors.


1.4.4 (2019-06-05)
------------------

* Add support for type attr.
* Add Python 3.7 and drop Python 3.3 support.
* Add support for double colon syntax.


1.4.3 (2018-09-6)
------------------

* Added add_label_class filter for CSS on form labels
* Removed compatibility code for unsupported Django versions
* Fixed support for non-value attributes in Django < 1.8
* Support non-value attributes in HTML5 by setting their value to True


1.4.2 (2018-03-19)
------------------

* update readme to make installation more clear
* shallow copy field before updating attributes
* drop Python 2.6 and Python 3.2 support
* always cast the result of render to a string
* fix import for django >= 2.0
* moved to jazzband


1.4.1 (2015-06-29)
------------------

* fixed a regression in django-widget-tweaks v1.4
  (the field is no longer deep copied).

1.4 (2015-06-27)
----------------

* Django 1.7, 1.8 and 1.9 support;
* setup.py is switched to setuptools;
* testing improvements;
* Python 3.4 support is added;
* Python 2.5 is not longer supported;
* bitbucket repository is no longer supported (development is moved to github).

1.3 (2013-04-05)
----------------

* added support for ``WIDGET_ERROR_CLASS`` and  ``WIDGET_REQUIRED_CLASS``
  template variables that affect ``{% render_field %}``.

1.2 (2013-03-23)
----------------

* new ``add_error_attr`` template filter;
* testing improvements.

1.1.2 (2012-06-06)
------------------

* support for template variables is added to ``render_field`` tag;
* new ``field_type`` and ``widget_type`` filters.

1.1.1 (2012-03-22)
------------------

* some issues with ``render_field`` tag are fixed.

1.1 (2012-03-22)
----------------

* ``render_field`` template tag.

1.0 (2012-02-06)
----------------

* filters return empty strings instead of raising exceptions if field is missing;
* test running improvements;
* python 3 support;
* undocumented 'behave' filter is removed.

0.3 (2011-03-04)
----------------

* ``add_error_class`` filter.

0.2.1 (2011-02-03)
------------------

* Attributes customized in widgets are preserved;
* no more extra whitespaces;
* tests;

0.1 (2011-01-12)
----------------

Initial release.
