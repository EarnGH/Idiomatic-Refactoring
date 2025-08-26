import re
from typing import Any, List, Tuple, Optional

from . import PostalCodeRuleInclusionType


def group_values(pattern: str, *values: str) -> List[Optional[Tuple[Any, ...]]]:
    return [
        (match.groups() if (match := re.match(pattern, value)) else None)
        for value in values
    ]


def cast_tuple_index_to_type(index: int, target_type: type, *tuples: Tuple) -> List[Tuple]:
    """Cast tuple index to type.

    Return list of tuples same as received but with index item casted to
    target_type.
    """
    return [
        tuple(
            target_type(entry) if i == index else entry
            for i, entry in enumerate(_tuple)
        )
        for _tuple in tuples
    ]


def compare_values(code: Optional[Tuple], start: Optional[Tuple], end: Optional[Tuple]) -> bool:
    if not code or not start:
        return False
    return start <= code if not end else start <= code <= end


def check_uk_postal_code(code: str, start: str, end: str) -> bool:
    """Check postal code for UK, split the code by regex."""
    pattern = r"^([A-Z]{1,2})([0-9]+)([A-Z]?) ?([0-9][A-Z]{2})$"
    code, start, end = group_values(pattern, code, start, end)
    code, start, end = cast_tuple_index_to_type(1, int, code, start, end)
    return compare_values(code, start, end)


def check_irish_postal_code(code: str, start: str, end: str) -> bool:
    """Check postal code for Ireland, split the code by regex."""
    pattern = r"([\dA-Z]{3}) ?([\dA-Z]{4})"
    code, start, end = group_values(pattern, code, start, end)
    return compare_values(code, start, end)


def check_any_postal_code(code: str, start: str, end: str) -> bool:
    """Fallback for any country not present in country_func_map."""
    return compare_values(code, start, end)


def check_postal_code_in_range(country: str, code: str, start: str, end: str) -> bool:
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
    if all(
        rule.inclusion_type == PostalCodeRuleInclusionType.INCLUDE
        for rule in results.keys()
    ):
        return any(results.values())
    if all(
        rule.inclusion_type == PostalCodeRuleInclusionType.EXCLUDE
        for rule in results.keys()
    ):
        return not any(results.values())
    return False


def filter_shipping_methods_by_postal_code_rules(shipping_methods, shipping_address):
    """Filter shipping methods for given address by postal code rules."""
    excluded_methods_by_postal_code = [
        method.pk
        for method in shipping_methods
        if not is_shipping_method_applicable_for_postal_code(shipping_address, method)
    ]
    return (
        shipping_methods.exclude(pk__in=excluded_methods_by_postal_code)
        if excluded_methods_by_postal_code
        else shipping_methods
    )
