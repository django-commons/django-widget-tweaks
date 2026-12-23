from datetime import date
from unittest import TestCase

from django.template import TemplateSyntaxError
from django.utils.safestring import mark_safe

from .forms import (
    render_field,
    render_choice_field,
    render_field_from_tag,
    render_form,
    MyForm,
)


def assertIn(value, obj):
    assert value in obj, f"{value} not in {obj}"


def assertNotIn(value, obj):
    assert value not in obj, f"{value} in {obj}"


# ===============================
#           Test cases
# ===============================


class SimpleAttrTest(TestCase):
    def test_attr(self):
        res = render_field("simple", "attr", "foo:bar")
        assertIn('type="text"', res)
        assertIn('name="simple"', res)
        assertIn('id="id_simple"', res)
        assertIn('foo="bar"', res)

    def test_attr_chaining(self):
        res = render_field("simple", "attr", "foo:bar", "attr", "bar:baz")
        assertIn('type="text"', res)
        assertIn('name="simple"', res)
        assertIn('id="id_simple"', res)
        assertIn('foo="bar"', res)
        assertIn('bar="baz"', res)

    def test_add_class(self):
        res = render_field("simple", "add_class", "foo")
        assertIn('class="foo"', res)

    def test_add_multiple_classes(self):
        res = render_field("simple", "add_class", "foo bar")
        assertIn('class="foo bar"', res)

    def test_add_class_chaining(self):
        res = render_field("simple", "add_class", "foo", "add_class", "bar")
        assertIn('class="bar foo"', res)

    def test_set_data(self):
        res = render_field("simple", "set_data", "key:value")
        assertIn('data-key="value"', res)

    def test_replace_type(self):
        res = render_field("simple", "attr", "type:date")
        self.assertTrue(res.count("type=") == 1, (res, res.count("type=")))
        assertIn('type="date"', res)

    def test_replace_hidden(self):
        res = render_field("simple", "attr", "type:hidden")
        self.assertTrue(res.count("type=") == 1, (res, res.count("type=")))
        assertIn('type="hidden"', res)


class ErrorsTest(TestCase):
    def _err_form(self):
        form = MyForm({"foo": "bar"})  # some random data
        form.is_valid()  # trigger form validation
        return form

    def test_error_class_no_error(self):
        res = render_field("simple", "add_error_class", "err")
        assertNotIn('class="err"', res)

    def test_error_class_error(self):
        form = self._err_form()
        res = render_field("simple", "add_error_class", "err", form=form)
        assertIn('class="err"', res)

    def test_required_class(self):
        res = render_field("simple", "add_required_class", "is-required")
        assertIn('class="is-required"', res)

    def test_required_class_requiredfield(self):
        form = self._err_form()
        res = render_field("simple", "add_required_class", "is-required", form=form)
        assertIn('class="is-required"', res)
        assertIn("required", res)

    def test_error_attr_no_error(self):
        res = render_field("simple", "add_error_attr", "aria-invalid:true")
        assertNotIn('aria-invalid="true"', res)

    def test_error_attr_error(self):
        form = self._err_form()
        res = render_field("simple", "add_error_attr", "aria-invalid:true", form=form)
        assertIn('aria-invalid="true"', res)

    def test_valid_class_unbound(self):
        res = render_field("simple", "add_valid_class", "is-valid")
        assertNotIn('class="is-valid"', res)

    def test_valid_class_bound_valid(self):
        form = MyForm({"simple": "ok"})
        res = render_field("simple", "add_valid_class", "is-valid", form=form)
        assertIn('class="is-valid"', res)

    def test_valid_class_preserves_existing_class(self):
        form = MyForm({"with_cls": "ok"})
        res = render_field("with_cls", "add_valid_class", "is-valid", form=form)
        assertIn('class="class0 is-valid"', res)

    def test_valid_class_bound_invalid(self):
        form = self._err_form()
        res = render_field("simple", "add_valid_class", "is-valid", form=form)
        assertNotIn('class="is-valid"', res)

    def test_valid_and_error_class_chaining(self):
        valid_form = MyForm({"simple": "ok"})
        valid_res = render_field(
            "simple",
            "add_error_class",
            "is-invalid",
            "add_valid_class",
            "is-valid",
            form=valid_form,
        )
        assertIn('class="is-valid"', valid_res)
        assertNotIn("is-invalid", valid_res)

        invalid_form = self._err_form()
        invalid_res = render_field(
            "simple",
            "add_error_class",
            "is-invalid",
            "add_valid_class",
            "is-valid",
            form=invalid_form,
        )
        assertIn('class="is-invalid"', invalid_res)
        assertNotIn("is-valid", invalid_res)

    def test_valid_class_silence_without_field(self):
        res = render_field("nothing", "add_valid_class", "is-valid")
        self.assertEqual(res, "")


class SilenceTest(TestCase):
    def test_silence_without_field(self):
        res = render_field("nothing", "attr", "foo:bar")
        self.assertEqual(res, "")
        res = render_field("nothing", "add_class", "some")
        self.assertEqual(res, "")
        res = render_field("nothing", "remove_attr", "some")
        self.assertEqual(res, "")


class CustomizedWidgetTest(TestCase):
    def test_attr(self):
        res = render_field("with_attrs", "attr", "foo:bar")
        assertIn('foo="bar"', res)
        assertNotIn('foo="baz"', res)
        assertIn('egg="spam"', res)

    def test_attr_chaining(self):
        res = render_field("with_attrs", "attr", "foo:bar", "attr", "bar:baz")
        assertIn('foo="bar"', res)
        assertNotIn('foo="baz"', res)
        assertIn('egg="spam"', res)
        assertIn('bar="baz"', res)

    def test_attr_class(self):
        res = render_field("with_cls", "attr", "foo:bar")
        assertIn('foo="bar"', res)
        assertIn('class="class0"', res)

    def test_default_attr(self):
        res = render_field("with_cls", "attr", "type:search")
        assertIn('class="class0"', res)
        assertIn('type="search"', res)

    def test_add_class(self):
        res = render_field("with_cls", "add_class", "class1")
        assertIn("class0", res)
        assertIn("class1", res)

    def test_add_class_chaining(self):
        res = render_field("with_cls", "add_class", "class1", "add_class", "class2")
        assertIn("class0", res)
        assertIn("class1", res)
        assertIn("class2", res)

    def test_remove_attr(self):
        res = render_field("with_attrs", "remove_attr", "foo")
        assertNotIn("foo", res)

    def test_remove_attr_keeps_other_attrs(self):
        res = render_field("with_attrs", "remove_attr", "foo")
        assertIn('egg="spam"', res)
        assertIn('id="id_with_attrs"', res)

    def test_remove_attr_does_not_change_the_form(self):
        res = render_form(
            '{{ form.with_attrs|remove_attr:"foo" }}{{ form.with_attrs }}'
        )
        self.assertEqual(res.count('foo="baz"'), 1)

    def test_remove_required(self):
        res = render_form('{{ form.simple|remove_attr:"required" }}{{ form.simple }}')
        self.assertEqual(res.count("required"), 1)
        self.assertEqual(res.count("<input"), 2)

    def test_remove_attr_chaining(self):
        res = render_field("with_cls", "remove_attr", "class", "add_class", "foo")
        assertIn('class="foo"', res)
        res = render_field("with_cls", "add_class", "foo", "remove_attr", "class")
        assertIn('class="foo"', res)
        res = render_field("simple", "attr", "foo:bar", "remove_attr", "required")
        assertIn('foo="bar"', res)
        assertNotIn("required", res)
        res = render_field("simple", "remove_attr", "required", "attr", "type:email")
        assertIn('type="email"', res)
        assertNotIn("required", res)

    def test_remove_attr_with_render_field(self):
        res = render_form(
            '{% render_field form.with_attrs|remove_attr:"foo" class+="bar" %}'
        )
        assertNotIn("foo", res)
        assertIn('class="bar"', res)
        assertIn('egg="spam"', res)


class FieldReuseTest(TestCase):
    def test_field_double_rendering_simple(self):
        res = render_form(
            '{{ form.simple }}{{ form.simple|attr:"foo:bar" }}{{ form.simple }}'
        )
        self.assertEqual(res.count("bar"), 1)

    def test_field_double_rendering_simple_css(self):
        res = render_form(
            '{{ form.simple }}{{ form.simple|add_class:"bar" }}{{ form.simple|add_class:"baz" }}'
        )
        self.assertEqual(res.count("baz"), 1)
        self.assertEqual(res.count("bar"), 1)

    def test_field_double_rendering_attrs(self):
        res = render_form(
            '{{ form.with_cls }}{{ form.with_cls|add_class:"bar" }}{{ form.with_cls }}'
        )
        self.assertEqual(res.count("class0"), 3)
        self.assertEqual(res.count("bar"), 1)


class TweakedFieldReuseTest(TestCase):
    def test_filter_result_rendered_twice(self):
        res = render_form(
            '{% with field=form.simple|attr:"foo:bar" %}'
            "{{ field }}{{ field }}{% endwith %}{{ form.simple }}"
        )
        self.assertEqual(res.count('foo="bar"'), 2)
        self.assertEqual(res.count("<input"), 3)

    def test_chained_filter_result_rendered_twice(self):
        res = render_form(
            '{% with field=form.simple|attr:"foo:bar"|add_class:"baz" %}'
            "{{ field }}{{ field }}{% endwith %}"
        )
        self.assertEqual(res.count('foo="bar"'), 2)
        self.assertEqual(res.count('class="baz"'), 2)

    def test_filter_result_passed_to_tag_twice(self):
        res = render_form(
            '{% with field=form.simple|attr:"foo:bar" %}'
            '{% render_field field class="a" %}{% render_field field class="b" %}'
            "{% endwith %}"
        )
        self.assertEqual(res.count('foo="bar"'), 2)
        self.assertEqual(res.count('class="a"'), 1)
        self.assertEqual(res.count('class="b"'), 1)


class HiddenInitialTest(TestCase):
    def test_hidden_initial_is_not_tweaked(self):
        res = render_field("with_initial", "attr", "id:foo", "add_class", "bar")
        self.assertEqual(res.count('id="foo"'), 1)
        self.assertEqual(res.count('class="bar"'), 1)
        assertIn('id="initial-id_with_initial"', res)

    def test_hidden_initial_with_render_field(self):
        res = render_form('{% render_field form.with_initial id="foo" class+="bar" %}')
        self.assertEqual(res.count('id="foo"'), 1)
        self.assertEqual(res.count('class="bar"'), 1)
        assertIn('id="initial-id_with_initial"', res)

    def test_hidden_initial_with_remove_attr(self):
        res = render_field("with_initial", "remove_attr", "required", "attr", "a:b")
        assertNotIn("required", res)
        self.assertEqual(res.count('a="b"'), 1)
        assertIn('type="hidden" name="initial-with_initial"', res)


class InputTypeReuseTest(TestCase):
    def test_filter_does_not_change_later_renderings(self):
        res = render_form('{{ form.simple|attr:"type:email" }}{{ form.simple }}')
        self.assertEqual(res.count('type="email"'), 1)
        self.assertEqual(res.count('type="text"'), 1)

    def test_tag_does_not_change_later_renderings(self):
        res = render_form(
            '{% render_field form.simple type="email" %}'
            "{% render_field form.simple %}{{ form.simple }}"
        )
        self.assertEqual(res.count('type="email"'), 1)
        self.assertEqual(res.count('type="text"'), 2)

    def test_tag_changes_type_twice(self):
        res = render_form(
            '{% render_field form.simple type="email" %}'
            '{% render_field form.simple id="other" type="hidden" %}'
        )
        self.assertEqual(res.count('type="email"'), 1)
        self.assertEqual(res.count('type="hidden"'), 1)

    def test_widget_of_the_form_is_not_changed(self):
        form = MyForm()
        render_form('{% render_field form.simple type="email" %}', form=form)
        render_form('{{ form.simple|attr:"type:email" }}', form=form)
        self.assertEqual(form.fields["simple"].widget.input_type, "text")

    def test_other_widgets_keep_their_type(self):
        res = render_form(
            '{% with field=form.simple|attr:"type:email" %}'
            "{{ field.as_hidden }}{{ field.as_textarea }}{{ field }}{% endwith %}"
        )
        self.assertEqual(res.count('type="hidden"'), 1)
        self.assertEqual(res.count("<textarea"), 1)
        self.assertEqual(res.count('type="email"'), 1)

    def test_hidden_initial_keeps_its_type(self):
        res = render_field("with_initial", "attr", "type:email")
        assertIn('type="email" name="with_initial"', res)
        assertIn('type="hidden" name="initial-with_initial"', res)
        res = render_form('{% render_field form.with_initial type="email" %}')
        assertIn('type="email" name="with_initial"', res)
        assertIn('type="hidden" name="initial-with_initial"', res)

    def test_first_type_wins(self):
        res = render_field("simple", "attr", "type:email", "attr", "type:url")
        assertIn('type="email"', res)
        res = render_form('{% render_field form.simple|attr:"type:email" type="url" %}')
        assertIn('type="email"', res)

    def test_tag_type_without_field(self):
        res = render_form('{% render_field form.nothing type="email" %}')
        self.assertEqual(res, "")


class SimpleRenderFieldTagTest(TestCase):
    def test_missing_field_argument(self):
        with self.assertRaisesRegex(
            TemplateSyntaxError, "'render_field' tag requires a form field"
        ):
            render_form("{% render_field %}")

    def test_attr(self):
        res = render_field_from_tag("simple", 'foo="bar"')
        assertIn('type="text"', res)
        assertIn('name="simple"', res)
        assertIn('id="id_simple"', res)
        assertIn('foo="bar"', res)

    def test_multiple_attrs(self):
        res = render_field_from_tag("simple", 'foo="bar"', 'bar="baz"')
        assertIn('type="text"', res)
        assertIn('name="simple"', res)
        assertIn('id="id_simple"', res)
        assertIn('foo="bar"', res)
        assertIn('bar="baz"', res)


class RenderFieldTagSilenceTest(TestCase):
    def test_silence_without_field(self):
        res = render_field_from_tag("nothing", 'foo="bar"')
        self.assertEqual(res, "")
        res = render_field_from_tag("nothing", 'class+="some"')
        self.assertEqual(res, "")


class RenderFieldTagCustomizedWidgetTest(TestCase):
    def test_attr(self):
        res = render_field_from_tag("with_attrs", 'foo="bar"')
        assertIn('foo="bar"', res)
        assertNotIn('foo="baz"', res)
        assertIn('egg="spam"', res)

    def test_multiple_attrs(self):
        res = render_field_from_tag("with_attrs", 'foo="bar"', 'bar="baz"')
        assertIn('foo="bar"', res)
        assertNotIn('foo="baz"', res)
        assertIn('egg="spam"', res)
        assertIn('bar="baz"', res)

    def test_attr_class(self):
        res = render_field_from_tag("with_cls", 'foo="bar"')
        assertIn('foo="bar"', res)
        assertIn('class="class0"', res)

    def test_default_attr(self):
        res = render_field_from_tag("with_cls", 'type="search"')
        assertIn('class="class0"', res)
        assertIn('type="search"', res)

    def test_append_attr(self):
        res = render_field_from_tag("with_cls", 'class+="class1"')
        assertIn("class0", res)
        assertIn("class1", res)

    def test_duplicate_append_attr(self):
        res = render_field_from_tag("with_cls", 'class+="class1"', 'class+="class2"')
        assertIn("class0", res)
        assertIn("class1", res)
        assertIn("class2", res)

    def test_hyphenated_attributes(self):
        res = render_field_from_tag("with_cls", 'data-foo="bar"')
        assertIn('data-foo="bar"', res)
        assertIn('class="class0"', res)

    def test_alpinejs_event_modifier(self):
        res = render_field_from_tag(
            "simple", '@click.away="open=false"', 'x-on::click.away="open=false"'
        )
        assertIn('@click.away="open=false"', res)
        assertIn('x-on:click.away="open=false"', res)


class RenderFieldWidgetClassesTest(TestCase):
    def test_use_widget_required_class(self):
        res = render_form(
            "{% render_field form.simple %}", WIDGET_REQUIRED_CLASS="required_class"
        )
        assertIn('class="required_class"', res)

    def test_use_widget_error_class(self):
        res = render_form(
            "{% render_field form.simple %}",
            form=MyForm({}),
            WIDGET_ERROR_CLASS="error_class",
        )
        assertIn('class="error_class"', res)

    def test_use_widget_error_class_with_other_classes(self):
        res = render_form(
            '{% render_field form.simple class="blue" %}',
            form=MyForm({}),
            WIDGET_ERROR_CLASS="error_class",
        )
        assertIn('class="blue error_class"', res)

    def test_use_widget_required_class_with_other_classes(self):
        res = render_form(
            '{% render_field form.simple class="blue" %}',
            form=MyForm({}),
            WIDGET_REQUIRED_CLASS="required_class",
        )
        assertIn('class="blue required_class"', res)

    def test_use_widget_valid_class_unbound(self):
        res = render_form(
            "{% render_field form.simple %}",
            WIDGET_VALID_CLASS="valid_class",
        )
        assertNotIn("valid_class", res)

    def test_use_widget_valid_class_bound_valid(self):
        res = render_form(
            "{% render_field form.simple %}",
            form=MyForm({"simple": "ok"}),
            WIDGET_VALID_CLASS="valid_class",
        )
        assertIn('class="valid_class"', res)

    def test_use_widget_valid_class_bound_invalid(self):
        res = render_form(
            "{% render_field form.simple %}",
            form=MyForm({}),
            WIDGET_VALID_CLASS="valid_class",
        )
        assertNotIn("valid_class", res)


class RenderFieldTagFieldReuseTest(TestCase):
    def test_field_double_rendering_simple(self):
        res = render_form(
            '{{ form.simple }}{% render_field form.simple foo="bar" %}{% render_field form.simple %}'
        )
        self.assertEqual(res.count("bar"), 1)

    def test_field_double_rendering_simple_css(self):
        res = render_form(
            '{% render_field form.simple %}{% render_field form.simple class+="bar" %}{% render_field form.simple class+="baz" %}'
        )
        self.assertEqual(res.count("baz"), 1)
        self.assertEqual(res.count("bar"), 1)

    def test_field_double_rendering_attrs(self):
        res = render_form(
            '{% render_field form.with_cls %}{% render_field form.with_cls class+="bar" %}{% render_field form.with_cls %}'
        )
        self.assertEqual(res.count("class0"), 3)
        self.assertEqual(res.count("bar"), 1)

    def test_field_double_rendering_id(self):
        res = render_form(
            "{{ form.simple }}"
            '{% render_field form.simple id="id_1" %}'
            '{% render_field form.simple id="id_2" %}'
        )
        self.assertEqual(res.count("id_1"), 1)
        self.assertEqual(res.count("id_2"), 1)

    def test_field_double_rendering_id_name(self):
        res = render_form(
            "{{ form.simple }}"
            '{% render_field form.simple id="id_1" name="n_1" %}'
            '{% render_field form.simple id="id_2" name="n_2" %}'
        )
        self.assertEqual(res.count("id_1"), 1)
        self.assertEqual(res.count("id_2"), 1)
        self.assertEqual(res.count("n_1"), 1)
        self.assertEqual(res.count("n_2"), 1)

    def test_field_double_rendering_id_class(self):
        res = render_form(
            "{{ form.simple }}"
            '{% render_field form.simple id="id_1" class="c_1" %}'
            '{% render_field form.simple id="id_2" class="c_2" %}'
        )
        self.assertEqual(res.count("id_1"), 1)
        self.assertEqual(res.count("id_2"), 1)
        self.assertEqual(res.count("c_1"), 1)
        self.assertEqual(res.count("c_2"), 1)

    def test_field_double_rendering_name_class(self):
        res = render_form(
            "{{ form.simple }}"
            '{% render_field form.simple name="n_1" class="c_1" %}'
            '{% render_field form.simple name="n_2" class="c_2" %}'
        )
        self.assertEqual(res.count("n_1"), 1)
        self.assertEqual(res.count("n_2"), 1)
        self.assertEqual(res.count("c_1"), 1)
        self.assertEqual(res.count("c_2"), 1)

    def test_field_double_rendering_simple_again(self):
        res = render_form('{% render_field form.simple foo="bar" v-model="username" %}')
        self.assertEqual(res.count('v-model="username"'), 1)

    def test_render_field_nested_quotes(self):
        res = render_form(
            "{% render_field form.simple ::class=\"{'is-invalid': formFields.username.errors.length}\" %}"
        )
        assertIn(
            ':class="{&#x27;is-invalid&#x27;: formFields.username.errors.length}"', res
        )

    def test_render_field_nested_double_quotes_in_single(self):
        res = render_form(
            "{% render_field form.simple ::class='{\"is-invalid\": formFields.username.errors.length}' %}"
        )
        assertIn(
            ':class="{&quot;is-invalid&quot;: formFields.username.errors.length}"', res
        )

    def test_quotes_in_expression(self):
        res = render_form(
            """{% render_field form.simple x-bind::required="makeRequired == 'yes'" %}"""
        )
        assertIn('x-bind:required="makeRequired == &#x27;yes&#x27;"', res)

    def test_escaped_quotes(self):
        res = render_form(r"""{% render_field form.simple title="a \"b\" c" %}""")
        assertIn('title="a &quot;b&quot; c"', res)

    def test_filter_with_quoted_argument(self):
        res = render_form(
            """{% render_field form.simple value=day|date:"Y-m-d" %}""",
            day=date(2026, 1, 2),
        )
        assertIn('value="2026-01-02"', res)

    def test_filter_argument_with_spaces(self):
        res = render_form(
            """{% render_field form.simple value=day|date:"j N Y" %}""",
            day=date(2026, 1, 2),
        )
        assertIn('value="2 Jan. 2026"', res)
        res = render_form(
            """{% render_field form.simple title="a b"|default:"c d" %}"""
        )
        assertIn('title="a b"', res)

    def test_translated_value(self):
        res = render_form(
            """{% render_field form.simple placeholder=_("Type here") %}"""
        )
        assertIn('placeholder="Type here"', res)

    def test_text_after_closing_quote_is_an_error(self):
        with self.assertRaises(TemplateSyntaxError):
            render_form("""{% render_field form.simple foo="bar"baz %}""")

    def test_attribute_without_a_value_is_an_error(self):
        with self.assertRaises(TemplateSyntaxError):
            render_form("{% render_field form.simple foo %}")

    def test_unclosed_quote_is_an_error(self):
        with self.assertRaises(TemplateSyntaxError):
            render_form("""{% render_field form.simple foo="bar %}""")


class RenderFieldTagUseTemplateVariableTest(TestCase):
    def test_use_template_variable_in_parameters(self):
        res = render_form(
            '{% render_field form.with_attrs egg+="pahaz" placeholder=form.with_attrs.label %}'
        )
        assertIn('egg="spam pahaz"', res)
        assertIn('placeholder="With attrs"', res)


class RenderFieldTagBooleanAttributeTest(TestCase):
    def test_checked_true_renders_bare_attribute(self):
        res = render_form(
            "{% render_field form.flag checked=is_checked %}", is_checked=True
        )
        assertIn("checked", res)
        assertNotIn('checked="True"', res)

    def test_checked_false_omits_attribute(self):
        res = render_form(
            "{% render_field form.flag checked=is_checked %}", is_checked=False
        )
        assertNotIn("checked", res)

    def test_literal_booleans(self):
        res = render_form("{% render_field form.flag checked=True %}")
        assertIn(" checked ", res)
        res = render_form("{% render_field form.flag checked=False %}")
        assertNotIn("checked", res)

    def test_boolean_without_field(self):
        res = render_form("{% render_field form.nothing checked=True %}")
        self.assertEqual(res, "")

    def test_quoted_boolean_is_a_string(self):
        res = render_form('{% render_field form.simple aria-hidden="False" %}')
        assertIn('aria-hidden="False"', res)

    def test_appended_value_is_a_string(self):
        res = render_form("{% render_field form.with_cls class+=number %}", number=5)
        assertIn('class="class0 5"', res)
        res = render_form("{% render_field form.with_cls class+=flag %}", flag=True)
        assertIn('class="class0 True"', res)


class RenderFieldTagEscapingTest(TestCase):
    def test_literal_is_escaped(self):
        res = render_form('{% render_field form.simple title="<a & b>" %}')
        assertIn('title="&lt;a &amp; b&gt;"', res)

    def test_safe_variable_is_escaped(self):
        res = render_form(
            "{% render_field form.simple title=value %}",
            value=mark_safe('" onfocus="alert(1)'),
        )
        assertIn('title="&quot; onfocus=&quot;alert(1)"', res)

    def test_safe_filter_is_escaped(self):
        res = render_form(
            "{% render_field form.simple title=value|safe %}", value='"><script>'
        )
        assertNotIn("<script>", res)

    def test_appended_value_is_escaped(self):
        res = render_form(
            "{% render_field form.simple class+=value %}", value=mark_safe('a" b="c')
        )
        assertIn('class="a&quot; b=&quot;c"', res)


class RenderFieldFilter_field_type_widget_type_Test(TestCase):
    def test_field_type_widget_type_rendering_simple(self):
        res = render_form(
            '<div class="{{ form.simple|field_type }} {{ form.simple|widget_type }} {{ form.simple.html_name }}">{{ form.simple }}</div>'
        )
        assertIn('class="charfield textinput simple"', res)


class RenderFieldTagNonValueAttribute(TestCase):
    def test_field_non_value(self):
        res = render_form('{{ form.simple|attr:"foo" }}')
        assertIn("foo", res)
        assertNotIn("foo=", res)

    def test_field_empty_value(self):
        res = render_form('{{ form.simple|attr:"foo:" }}')
        assertIn('foo=""', res)

    def test_field_other_value(self):
        res = render_form('{{ form.simple|attr:"foo:bar" }}')
        assertIn('foo="bar"', res)

    def test_field_double_colon(self):
        res = render_form('{{ form.simple|attr:"v-bind::class:value" }}')
        assertIn('v-bind:class="value"', res)

    def test_field_double_colon_morethanone(self):
        res = render_form('{{ form.simple|attr:"v-bind::class:{active:True}" }}')
        assertIn('v-bind:class="{active:True}"', res)

    def test_field_arroba(self):
        res = render_form('{{ form.simple|attr:"@click:onClick" }}')
        assertIn('@click="onClick"', res)

    def test_field_arroba_dot(self):
        res = render_form('{{ form.simple|attr:"@click.prevent:onClick" }}')
        assertIn('@click.prevent="onClick"', res)

    def test_field_double_colon_missing(self):
        res = render_form('{{ form.simple|attr:"::class:{active:True}" }}')
        assertIn(':class="{active:True}"', res)


class SelectFieldTest(TestCase):
    def test_parent_field(self):
        res = render_field("choice", "attr", "foo:bar")
        assertIn("select", res)
        assertIn('name="choice"', res)
        assertIn('id="id_choice"', res)
        assertIn('foo="bar"', res)
        assertIn('<option value="1">one</option>', res)
        assertIn('<option value="2">two</option>', res)

    def test_rendering_id_class(self):
        res = render_form(
            '{% render_field form.choice id="id_1" class="c_1" %}'
            '{% render_field form.choice id="id_2" class="c_2" %}'
        )
        self.assertEqual(res.count("id_1"), 1)
        self.assertEqual(res.count("id_2"), 1)
        self.assertEqual(res.count("c_1"), 1)
        self.assertEqual(res.count("c_2"), 1)


class RadioFieldTest(TestCase):
    def test_first_choice(self):
        res = render_choice_field("radio", 0, "attr", "foo:bar")
        assertIn('type="radio"', res)
        assertIn('name="radio"', res)
        assertIn('value="option1"', res)
        assertIn('id="id_radio_0"', res)
        assertIn('foo="bar"', res)

    def test_second_choice(self):
        res = render_choice_field("radio", 1, "attr", "foo:bar")
        assertIn('type="radio"', res)
        assertIn('name="radio"', res)
        assertIn('value="option2"', res)
        assertIn('id="id_radio_1"', res)
        assertIn('foo="bar"', res)

    def test_rendering_id_class(self):
        res = render_form(
            '{% render_field form.radio.0 id="id_1" class="c_1" %}'
            '{% render_field form.radio.1 id="id_2" class="c_2" %}'
        )
        self.assertEqual(res.count("id_1"), 1)
        self.assertEqual(res.count("id_2"), 1)
        self.assertEqual(res.count("c_1"), 1)
        self.assertEqual(res.count("c_2"), 1)

    def test_choice_rendered_twice(self):
        res = render_form(
            '{% with choice=form.radio.0|attr:"foo:bar" %}'
            "{{ choice }}|{{ choice }}{% endwith %}"
        )
        first, second = res.split("|")
        self.assertEqual(first, second)
        assertIn('foo="bar"', first)

    def test_choices_are_not_changed(self):
        res = render_form(
            '{% for choice in form.radio %}{{ choice|add_class:"foo" }}{% endfor %}'
            '{% for choice in form.radio %}{{ choice|add_class:"foo" }}{% endfor %}'
            "{% for choice in form.radio %}{{ choice.tag }}{% endfor %}"
        )
        self.assertEqual(res.count('class="foo"'), 4)
        self.assertEqual(res.count("<input"), 6)

    def test_replace_type(self):
        res = render_choice_field("radio", 0, "attr", "type:checkbox")
        assertIn('type="checkbox"', res)
        assertNotIn('type="radio"', res)

    def test_chaining(self):
        res = render_choice_field("radio", 0, "add_class", "foo", "add_class", "bar")
        assertIn('class="bar foo"', res)
        res = render_choice_field("radio", 0, "attr", "foo:1", "attr", "foo:2")
        assertIn('foo="1"', res)

    def test_remove_attr(self):
        res = render_choice_field("radio", 0, "remove_attr", "required")
        assertIn('id="id_radio_0"', res)
        assertNotIn("required", res)
        assertIn("required", render_form("{{ form.radio.0 }}"))
