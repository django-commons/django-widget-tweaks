import re
import types
from contextlib import contextmanager
from copy import copy
from django.template import Library, Node, TemplateSyntaxError

register = Library()


def silence_without_field(fn):
    def wrapped(field, attr):
        if not field:
            return ""
        return fn(field, attr)

    return wrapped


def _process_field_attributes(field, attr, process):
    # split attribute name and value from 'attr:value' string
    # params = attr.split(':', 1)
    # attribute = params[0]
    params = re.split(r"(?<!:):(?!:)", attr, maxsplit=1)
    # attribute = params[0]
    attribute = params[0].replace("::", ":")
    value = params[1] if len(params) == 2 else True
    return _process_field_attribute_value(field, attribute, value, process)


def _process_field_attribute_value(field, attribute, value, process):
    # render_field calls this without the silence_without_field decorator
    if not field:
        return ""
    if not hasattr(field, "as_widget"):
        return _tweak_choice(field, (process, attribute, value))

    # Decorate field.as_widget method with updated attributes. The decorated
    # function is called with the field that is rendered, which is a later
    # copy of this one when filters are chained.
    field = copy(field)
    old_as_widget = field.as_widget.__func__

    def as_widget(self, widget=None, attrs=None, only_initial=False):
        if only_initial:
            # the hidden input for the initial value of the field stays as it is
            return old_as_widget(self, widget, attrs, only_initial)
        attrs = attrs or {}
        process(widget or self.field.widget, attrs, attribute, value)
        if attribute != "type":
            return old_as_widget(self, widget, attrs, only_initial)
        del attrs["type"]
        with _input_type(self.field.widget, value):
            return old_as_widget(self, widget, attrs, only_initial)

    field.as_widget = types.MethodType(as_widget, field)
    return field


@contextmanager
def _input_type(widget, input_type):
    """
    Change the input type of a widget while a field is rendered.

    The widget belongs to the form, so it gets its type back for the next
    time the field is rendered.
    """
    missing = object()
    old_input_type = vars(widget).get("input_type", missing)
    widget.input_type = input_type
    try:
        yield
    finally:
        if old_input_type is missing:
            del widget.input_type
        else:
            widget.input_type = old_input_type


def _tweak_choice(choice, tweak):
    """
    Tweak one choice of a field (a BoundWidget), such as one radio button.

    Django caches the choices of a field, so the attributes are changed in a
    copy of the data of the choice. The tweaks start from the original data
    and the latest one is applied first, as it is for a whole field.
    """
    choice = copy(choice)
    choice.tweaks = [tweak, *getattr(choice, "tweaks", [])]
    choice.untweaked_data = getattr(choice, "untweaked_data", choice.data)
    attrs = dict(choice.untweaked_data["attrs"])
    choice.data = {**choice.untweaked_data, "attrs": attrs}
    for process, attribute, value in choice.tweaks:
        process(choice.parent_widget, attrs, attribute, value)
        if attribute == "type":
            choice.data["type"] = attrs.pop("type")

    def tag(wrap_label=False):  # pylint: disable=unused-argument
        return type(choice).tag(choice, wrap_label=False)

    choice.tag = tag
    return choice


def _set_attr_process(
    widget, attrs, attribute, value
):  # pylint: disable=unused-argument
    attrs[attribute] = value


def _append_attr_process(widget, attrs, attribute, value):
    if attrs.get(attribute):
        attrs[attribute] += " " + value
    elif widget.attrs.get(attribute):
        attrs[attribute] = widget.attrs[attribute] + " " + value
    else:
        attrs[attribute] = value


@register.filter("attr")
@silence_without_field
def set_attr(field, attr):
    return _process_field_attributes(field, attr, _set_attr_process)


@register.filter("add_error_attr")
@silence_without_field
def add_error_attr(field, attr):
    if hasattr(field, "errors") and field.errors:
        return set_attr(field, attr)
    return field


@register.filter("append_attr")
@silence_without_field
def append_attr(field, attr):
    return _process_field_attributes(field, attr, _append_attr_process)


@register.filter("add_class")
@silence_without_field
def add_class(field, css_class):
    return append_attr(field, "class:" + css_class)


@register.filter("add_label_class")
@silence_without_field
def add_label_class(field, css_class):
    return field.label_tag(attrs={"class": css_class})


@register.filter("add_error_class")
@silence_without_field
def add_error_class(field, css_class):
    if hasattr(field, "errors") and field.errors:
        return add_class(field, css_class)
    return field


@register.filter("add_valid_class")
@silence_without_field
def add_valid_class(field, css_class):
    if (
        hasattr(field, "form")
        and field.form.is_bound
        and not (hasattr(field, "errors") and field.errors)
    ):
        return add_class(field, css_class)
    return field


@register.filter("add_required_class")
@silence_without_field
def add_required_class(field, css_class):
    if hasattr(field.field, "required") and field.field.required:
        return add_class(field, css_class)
    return field


@register.filter("set_data")
@silence_without_field
def set_data(field, data):
    return set_attr(field, "data-" + data)


@register.filter(name="field_type")
def field_type(field):
    """
    Template filter that returns field class name (in lower case).
    E.g. if field is CharField then {{ field|field_type }} will
    return 'charfield'.
    """
    if hasattr(field, "field") and field.field:
        return field.field.__class__.__name__.lower()
    return ""


@register.filter(name="widget_type")
def widget_type(field):
    """
    Template filter that returns field widget class name (in lower case).
    E.g. if field's widget is TextInput then {{ field|widget_type }} will
    return 'textinput'.
    """
    if (
        hasattr(field, "field")
        and hasattr(field.field, "widget")
        and field.field.widget
    ):
        return field.field.widget.__class__.__name__.lower()
    return ""


# ======================== render_field tag ==============================

ATTRIBUTE_RE = re.compile(
    r"""
    (?P<attr>
        [@\w:_\.-]+
    )
    (?P<sign>
        \+?=
    )
    (?P<value>
        .*  # anything else in the tag argument: the template engine parses it
    )
""",
    re.VERBOSE | re.UNICODE | re.DOTALL,
)


@register.tag
def render_field(parser, token):  # pylint: disable=too-many-locals
    """
    Render a form field using given attribute-value pairs

    Takes form field as first argument and list of attribute-value pairs for
    all other arguments.  Attribute-value pairs should be in the form of
    attribute=value or attribute="a value" for assignment and attribute+=value
    or attribute+="value" for appending.
    """
    error_msg = (
        f"{token.split_contents()[0]!r} tag requires a form field followed by "
        'a list of attributes and values in the form attr="value"'
    )
    try:
        bits = token.split_contents()
        tag_name = bits[0]  # noqa
        form_field = bits[1]
        attr_list = bits[2:]
    except (IndexError, ValueError) as exc:
        raise TemplateSyntaxError(error_msg) from exc

    form_field = parser.compile_filter(form_field)

    set_attrs = []
    append_attrs = []
    for pair in attr_list:
        match = ATTRIBUTE_RE.match(pair)
        if not match:
            raise TemplateSyntaxError(error_msg + f": {pair}")
        dct = match.groupdict()
        attr, sign, value = (
            dct["attr"],
            dct["sign"],
            parser.compile_filter(dct["value"]),
        )
        if sign == "=":
            set_attrs.append((attr, value))
        else:
            append_attrs.append((attr, value))

    return FieldAttributeNode(form_field, set_attrs, append_attrs)


class FieldAttributeNode(Node):
    def __init__(self, field, set_attrs, append_attrs):
        self.field = field
        self.set_attrs = set_attrs
        self.append_attrs = append_attrs

    def render(self, context):
        bounded_field = self.field.resolve(context)
        field = getattr(bounded_field, "field", None)
        if getattr(bounded_field, "errors", None) and "WIDGET_ERROR_CLASS" in context:
            bounded_field = append_attr(
                bounded_field, f'class:{context["WIDGET_ERROR_CLASS"]}'
            )
        valid_class = context.get("WIDGET_VALID_CLASS")
        if valid_class:
            bounded_field = add_valid_class(bounded_field, valid_class)
        if field and field.required and "WIDGET_REQUIRED_CLASS" in context:
            bounded_field = append_attr(
                bounded_field, f"class:{context['WIDGET_REQUIRED_CLASS']}"
            )
        for k, v in self.set_attrs:
            value = v.resolve(context)
            if isinstance(value, bool):
                # Django renders True as the bare attribute and leaves the
                # attribute out for False.
                bounded_field = _process_field_attribute_value(
                    bounded_field, k.replace("::", ":"), value, _set_attr_process
                )
            else:
                # Formatting gives a plain string, which is escaped when the
                # widget is rendered, even if the value is marked safe.
                bounded_field = set_attr(bounded_field, f"{k}:{value}")
        for k, v in self.append_attrs:
            bounded_field = append_attr(bounded_field, f"{k}:{v.resolve(context)}")
        return str(bounded_field)


# ======================== remove_attr tag ==============================


@register.filter("remove_attr")
@silence_without_field
def remove_attr(field, attr):
    def process(widget, attrs, attribute, value):  # pylint: disable=unused-argument
        attrs.pop(attribute, None)

    if not hasattr(field, "as_widget"):
        return _tweak_choice(field, (process, attr, None))

    # Render the field with a copy of its widget that does not have the
    # attribute, so that the form keeps its widget as it is. The filters that
    # are applied after this one read the attributes of the copy as well.
    widget = copy(field.field.widget)
    widget.attrs = {k: v for k, v in widget.attrs.items() if k != attr}
    if attr == "required":
        # Django adds this attribute itself when it renders a required field.
        widget.use_required_attribute = lambda initial: False
    field = copy(field)
    field.field = copy(field.field)
    field.field.widget = widget
    if "as_widget" in vars(field):
        # A filter that was applied before this one decorated as_widget for
        # the field as it was then.
        field.as_widget = types.MethodType(field.as_widget.__func__, field)
    return field
