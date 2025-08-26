import re
from typing import Any

from . import PostalCodeRuleInclusionType


def group_values(pattern, *values):
    result = []
    for value in values:
        try:
            match = re.match(pattern, value)
            result.append(match.groups() if match else None)
        except TypeError:
            result.append(None)
    return result


def cast_tuple_index_to_type(index, target_type, *tuples):
    """Cast tuple index to type.

    Return list of tuples same as received but with index item casted to
    target_type.
    """
    result = []
    for _tuple in tuples:
        try:
            to_result = tuple(
                target_type(entry) if i == index else entry
                for i, entry in enumerate(_tuple)
            )
            result.append(to_result)
        except TypeError:
            result.append(_tuple)
    return result


def compare_values(code, start, end):
    if not code or not start:
        return False
    return start <= code <= (end if end else code)


def check_uk_postal_code(code, start, end):
    """Check postal code for UK, split the code by regex.

    Example postal codes: BH20 2BC  (UK), IM16 7HF  (Isle of Man).
    """
    pattern = r"^([A-Z]{1,2})([0-9]+)([A-Z]?) ?([0-9][A-Z]{2})$"
    code, start, end = group_values(pattern, code, start, end)
    code, start, end = cast_tuple_index_to_type(1, int, code, start, end)
    return compare_values(code, start, end)


def check_irish_postal_code(code, start, end):
    """Check postal code for Ireland, split the code by regex.

    Example postal codes: A65 2F0A, A61 2F0G.
    """
    pattern = r"([\dA-Z]{3}) ?([\dA-Z]{4})"
    code, start, end = group_values(pattern, code, start, end)
    return compare_values(code, start, end)


def check_any_postal_code(code, start, end):
    """Fallback for any country not present in country_func_map.

    Perform simple lexicographical comparison without splitting to sections.
    """
    return compare_values(code, start, end)


def check_postal_code_in_range(country, code, start, end):
    country_func_map = {
        "GB": check_uk_postal_code,  # United Kingdom
        "IM": check_uk_postal_code,  # Isle of Man
        "GG": check_uk_postal_code,  # Guernsey
        "JE": check_uk_postal_code,  # Jersey
        "IE": check_irish_postal_code,  # Ireland
    }
    return country_func_map.get(country, check_any_postal_code)(code, start, end)


def check_shipping_method_for_postal_code(customer_shipping_address, method):
    country = customer_shipping_address.country.code
    postal_code = customer_shipping_address.postal_code
    postal_code_rules = method.postal_code_rules.all()
    return {
        rule: check_postal_code_in_range(country, postal_code, rule.start, rule.end)
        for rule in postal_code_rules
    }


def is_shipping_method_applicable_for_postal_code(
    customer_shipping_address, method
) -> bool:
    """Return if shipping method is applicable with the postal code rules."""
    results = check_shipping_method_for_postal_code(customer_shipping_address, method)
    if not results:
        return True
    inclusion_types = {rule.inclusion_type for rule in results.keys()}
    if inclusion_types == {PostalCodeRuleInclusionType.INCLUDE}:
        return any(results.values())
    if inclusion_types == {PostalCodeRuleInclusionType.EXCLUDE}:
        return not any(results.values())
    return False


def filter_shipping_methods_by_postal_code_rules(shipping_methods, shipping_address):
    """Filter shipping methods for given address by postal code rules."""
    excluded_methods_by_postal_code = [
        method.pk
        for method in shipping_methods
        if not is_shipping_method_applicable_for_postal_code(shipping_address, method)
    ]
    return shipping_methods.exclude(pk__in=excluded_methods_by_postal_code) if excluded_methods_by_postal_code else shipping_methods
