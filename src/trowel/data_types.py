"""
All data types from Click House:
select * from system.data_type_families;
"""

from typing import Any, overload


class ClickHouseType:
    """
    Base class for all Click House data types
    """
    name: str = ""
    case_insensitive: int = 0
    alias_to: str = ""

    def ddl(self) -> str:
        return self.name

    def resolve(self) -> "ClickHouseType":
        if self.alias_to:
            cls = globals().get(self.alias_to)
            if cls:
                return cls()
        return self

    def __repr__(self) -> str:
        return f"{self.name}()"


class StaticClickHouseType(ClickHouseType):
    """
    Base Static class for all Static Click House data types
    """
    def __repr__(self) -> str:
        return self.name


class AggregateFunction(ClickHouseType):
    name: str = "AggregateFunction"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, aggregate_function_name: Any, *types_of_arguments: Any) -> None:
        self.aggregate_function_name = aggregate_function_name
        self.types_of_arguments = types_of_arguments

    def ddl(self) -> str:
        func_args = ", ".join(
            t.ddl() if hasattr(t, "ddl") else str(t) for t in self.types_of_arguments
        )
        return f"{self.name}({self.aggregate_function_name}, {func_args})"

    def __repr__(self) -> str:
        func_args = ", ".join(repr(t) for t in self.types_of_arguments)
        return f"{self.name}('{self.aggregate_function_name}', {func_args})"


class Array(ClickHouseType):
    name: str = "Array"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, t: Any):
        self.t = t

    def ddl(self) -> str:
        t = self.t.ddl() if hasattr(self.t, "ddl") else str(self.t)
        return f"{self.name}({t})"

    def __repr__(self) -> str:
        return f"{self.name}({repr(self.t)})"


class BFloat16(StaticClickHouseType):
    name: str = "BFloat16"
    case_insensitive: int = 0
    alias_to: str = ""


class BIGINT(StaticClickHouseType):
    name: str = "BIGINT"
    case_insensitive: int = 1
    alias_to: str = "Int64"


class BIGINT_SIGNED(StaticClickHouseType):
    name: str = "BIGINT SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int64"


class BIGINT_UNSIGNED(StaticClickHouseType):
    name: str = "BIGINT UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int64"


class BINARY(StaticClickHouseType):
    name: str = "BINARY"
    case_insensitive: int = 1
    alias_to: str = "FixedString"


class BINARY_LARGE_OBJECT(StaticClickHouseType):
    name: str = "BINARY LARGE OBJECT"
    case_insensitive: int = 1
    alias_to: str = "String"


class BINARY_VARYING(StaticClickHouseType):
    name: str = "BINARY VARYING"
    case_insensitive: int = 1
    alias_to: str = "String"


class BIT(StaticClickHouseType):
    name: str = "BIT"
    case_insensitive: int = 1
    alias_to: str = "UInt64"


class BLOB(StaticClickHouseType):
    name: str = "BLOB"
    case_insensitive: int = 1
    alias_to: str = "String"


class BYTE(StaticClickHouseType):
    name: str = "BYTE"
    case_insensitive: int = 1
    alias_to: str = "Int8"


class BYTEA(StaticClickHouseType):
    name: str = "BYTEA"
    case_insensitive: int = 1
    alias_to: str = "String"


class Bool(StaticClickHouseType):
    name: str = "Bool"
    case_insensitive: int = 1
    alias_to: str = ""


class BOOL(StaticClickHouseType):
    name: str = "bool"
    case_insensitive: int = 1
    alias_to: str = "Bool"


class BOOLEAN(StaticClickHouseType):
    name: str = "boolean"
    case_insensitive: int = 1
    alias_to: str = "Bool"


class CHAR(StaticClickHouseType):
    name: str = "CHAR"
    case_insensitive: int = 1
    alias_to: str = "String"


class CHAR_LARGE_OBJECT(StaticClickHouseType):
    name: str = "CHAR LARGE OBJECT"
    case_insensitive: int = 1
    alias_to: str = "String"


class CHAR_VARYING(StaticClickHouseType):
    name: str = "CHAR VARYING"
    case_insensitive: int = 1
    alias_to: str = "String"


class CHARACTER(StaticClickHouseType):
    name: str = "CHARACTER"
    case_insensitive: int = 1
    alias_to: str = "String"


class CHARACTER_LARGE_OBJECT(StaticClickHouseType):
    name: str = "CHARACTER LARGE OBJECT"
    case_insensitive: int = 1
    alias_to: str = "String"


class CHARACTER_VARYING(StaticClickHouseType):
    name: str = "CHARACTER VARYING"
    case_insensitive: int = 1
    alias_to: str = "String"


class CLOB(StaticClickHouseType):
    name: str = "CLOB"
    case_insensitive: int = 1
    alias_to: str = "String"


class DOUBLE(StaticClickHouseType):
    name: str = "DOUBLE"
    case_insensitive: int = 1
    alias_to: str = "Float64"


class DOUBLE_PRECISION(StaticClickHouseType):
    name: str = "DOUBLE PRECISION"
    case_insensitive: int = 1
    alias_to: str = "Float64"


class Date(StaticClickHouseType):
    name: str = "Date"
    case_insensitive: int = 1
    alias_to: str = ""


class Date32(StaticClickHouseType):
    name: str = "Date32"
    case_insensitive: int = 1
    alias_to: str = ""


class DateTime(ClickHouseType):
    name: str = "DateTime"
    case_insensitive: int = 1
    alias_to: str = ""

    def __init__(self, timezone: str | None = None) -> None:
        self.timezone = timezone

    def ddl(self) -> str:
        if self.timezone:
            return f"{self.name}('{self.timezone}')"
        return self.name

    def __repr__(self) -> str:
        if self.timezone:
            return f"{self.name}('{self.timezone}')"
        return f"{self.name}()"


class DateTime32(StaticClickHouseType):
    name: str = "DateTime32"
    case_insensitive: int = 1
    alias_to: str = ""


class DateTime64(ClickHouseType):
    name: str = "DateTime64"
    case_insensitive: int = 1
    alias_to: str = ""

    def __init__(
        self, precision: int | None = None, timezone: str | None = None
    ) -> None:
        self.precision = precision
        self.timezone = timezone

    def ddl(self) -> str:
        if self.precision is not None and self.timezone:
            return f"{self.name}({self.precision}, '{self.timezone}')"
        elif self.precision is not None:
            return f"{self.name}({self.precision})"
        return self.name

    def __repr__(self) -> str:
        if self.precision is not None and self.timezone:
            return f"{self.name}({self.precision}, '{self.timezone}')"
        elif self.precision is not None:
            return f"{self.name}({self.precision})"
        return f"{self.name}()"


class Decimal(ClickHouseType):
    name: str = "Decimal"
    case_insensitive: int = 1
    alias_to: str = ""

    def __init__(self, p: int | None = None, s: int | None = None) -> None:
        self.p = p
        self.s = s

    def ddl(self) -> str:
        if self.p is not None and self.s is not None:
            return f"{self.name}({self.p}, {self.s})"
        elif self.p is not None:
            return f"{self.name}({self.p})"
        return self.name

    def __repr__(self) -> str:
        if self.p is not None and self.s is not None:
            return f"{self.name}({self.p}, {self.s})"
        elif self.p is not None:
            return f"{self.name}({self.p})"
        return f"{self.name}()"


class DEC(Decimal):
    name: str = "DEC"
    case_insensitive: int = 1
    alias_to: str = "Decimal"


class Decimal32(ClickHouseType):
    name: str = "Decimal32"
    case_insensitive: int = 1
    alias_to: str = ""

    def __init__(self, s: int) -> None:
        self.s = s

    def ddl(self) -> str:
        return f"{self.name}({self.s})"

    def __repr__(self) -> str:
        return f"{self.name}({self.s})"


class Decimal64(Decimal32):
    name: str = "Decimal64"
    case_insensitive: int = 1
    alias_to: str = ""


class Decimal128(Decimal32):
    name: str = "Decimal128"
    case_insensitive: int = 1
    alias_to: str = ""


class Decimal256(Decimal32):
    name: str = "Decimal256"
    case_insensitive: int = 1
    alias_to: str = ""


class Dynamic(ClickHouseType):
    name: str = "Dynamic"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, max_types: int | None = None) -> None:
        self.max_types = max_types

    def ddl(self) -> str:
        if self.max_types is not None:
            return f"{self.name}(max_types={self.max_types})"
        return self.name

    def __repr__(self) -> str:
        if self.max_types is not None:
            return f"{self.name}(max_types={self.max_types})"
        return f"{self.name}()"


class Enum(ClickHouseType):
    name: str = "Enum"
    case_insensitive: int = 1
    alias_to: str = ""

    @overload
    def __init__(self, *args: str) -> None:
        ...

    @overload
    def __init__(self, **kwargs: int) -> None:
        ...

    def __init__(self, *args: str, **kwargs: int) -> None:
        """Examples:

        args example: Enum("hello", "world") -> Enum('hello', 'world')

        kwargs example: Enum(hello=1, world=2) -> Enum('hello' = 1, 'world' = 2)
        """
        if kwargs and args:
            raise ValueError("Enum accepts either *args or **kwargs, not both")
        self.enum_args: list[str] = list(args)
        self.enum_kwargs: dict[str, int] = kwargs.copy()

    def ddl(self) -> str:
        if self.enum_args:
            args = ", ".join(f"'{k}'" for k in self.enum_args)
            return f"{self.name}({args})"
        else:
            pairs = ", ".join(f"'{k}' = {v}" for k, v in self.enum_kwargs.items())
            return f"{self.name}({pairs})"

    def __repr__(self) -> str:
        if self.enum_args:
            args = ", ".join(repr(k) for k in self.enum_args)
            return f"{self.name}({args})"
        else:
            kwargs = ", ".join(f"{k}={v}" for k, v in self.enum_kwargs.items())
            return f"{self.name}({kwargs})"


class ENUM(Enum):
    name: str = "ENUM"
    case_insensitive: int = 1
    alias_to: str = "Enum"


class Enum8(Enum):
    name: str = "Enum8"
    case_insensitive: int = 0
    alias_to: str = ""


class Enum16(Enum):
    name: str = "Enum16"
    case_insensitive: int = 0
    alias_to: str = ""


class FIXED(Decimal):
    name: str = "FIXED"
    case_insensitive: int = 1
    alias_to: str = "Decimal"


class FixedString(ClickHouseType):
    name: str = "FixedString"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, n: int) -> None:
        self.n = n

    def ddl(self) -> str:
        return f"{self.name}({self.n})"

    def __repr__(self) -> str:
        return f"{self.name}({self.n})"


class FLOAT(StaticClickHouseType):
    name: str = "FLOAT"
    case_insensitive: int = 1
    alias_to: str = "Float32"


class Float32(StaticClickHouseType):
    name: str = "Float32"
    case_insensitive: int = 0
    alias_to: str = ""


class Float64(StaticClickHouseType):
    name: str = "Float64"
    case_insensitive: int = 0
    alias_to: str = ""


class GEOMETRY(StaticClickHouseType):
    name: str = "GEOMETRY"
    case_insensitive: int = 1
    alias_to: str = "String"


class INET4(StaticClickHouseType):
    name: str = "INET4"
    case_insensitive: int = 1
    alias_to: str = "IPv4"


class INET6(StaticClickHouseType):
    name: str = "INET6"
    case_insensitive: int = 1
    alias_to: str = "IPv6"


class INT(StaticClickHouseType):
    name: str = "INT"
    case_insensitive: int = 1
    alias_to: str = "Int32"


class INT_SIGNED(StaticClickHouseType):
    name: str = "INT SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int32"


class INT_UNSIGNED(StaticClickHouseType):
    name: str = "INT UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt32"


class INT1(StaticClickHouseType):
    name: str = "INT1"
    case_insensitive: int = 1
    alias_to: str = "Int8"


class INT1_SIGNED(StaticClickHouseType):
    name: str = "INT1 SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int8"


class INT1_UNSIGNED(StaticClickHouseType):
    name: str = "INT1 UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt8"


class INTEGER(StaticClickHouseType):
    name: str = "INTEGER"
    case_insensitive: int = 1
    alias_to: str = "Int32"


class INTEGER_SIGNED(StaticClickHouseType):
    name: str = "INTEGER SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int32"


class INTEGER_UNSIGNED(StaticClickHouseType):
    name: str = "INTEGER UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt32"


class IPv4(StaticClickHouseType):
    name: str = "IPv4"
    case_insensitive: int = 0
    alias_to: str = ""


class IPv6(StaticClickHouseType):
    name: str = "IPv6"
    case_insensitive: int = 0
    alias_to: str = ""


class Int8(StaticClickHouseType):
    name: str = "Int8"
    case_insensitive: int = 0
    alias_to: str = ""


class Int16(StaticClickHouseType):
    name: str = "Int16"
    case_insensitive: int = 0
    alias_to: str = ""


class Int32(StaticClickHouseType):
    name: str = "Int32"
    case_insensitive: int = 0
    alias_to: str = ""


class Int64(StaticClickHouseType):
    name: str = "Int64"
    case_insensitive: int = 0
    alias_to: str = ""


class Int128(StaticClickHouseType):
    name: str = "Int128"
    case_insensitive: int = 0
    alias_to: str = ""


class Int256(StaticClickHouseType):
    name: str = "Int256"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalDay(StaticClickHouseType):
    name: str = "IntervalDay"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalHour(StaticClickHouseType):
    name: str = "IntervalHour"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalMicrosecond(StaticClickHouseType):
    name: str = "IntervalMicrosecond"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalMillisecond(StaticClickHouseType):
    name: str = "IntervalMillisecond"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalMinute(StaticClickHouseType):
    name: str = "IntervalMinute"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalMonth(StaticClickHouseType):
    name: str = "IntervalMonth"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalNanosecond(StaticClickHouseType):
    name: str = "IntervalNanosecond"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalQuarter(StaticClickHouseType):
    name: str = "IntervalQuarter"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalSecond(StaticClickHouseType):
    name: str = "IntervalSecond"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalWeek(StaticClickHouseType):
    name: str = "IntervalWeek"
    case_insensitive: int = 0
    alias_to: str = ""


class IntervalYear(StaticClickHouseType):
    name: str = "IntervalYear"
    case_insensitive: int = 0
    alias_to: str = ""


class JSON(StaticClickHouseType):
    name: str = "JSON"
    case_insensitive: int = 1
    alias_to: str = ""


class LONGBLOB(StaticClickHouseType):
    name: str = "LONGBLOB"
    case_insensitive: int = 1
    alias_to: str = "String"


class LONGTEXT(StaticClickHouseType):
    name: str = "LONGTEXT"
    case_insensitive: int = 1
    alias_to: str = "String"


class LineString(StaticClickHouseType):
    name: str = "LineString"
    case_insensitive: int = 0
    alias_to: str = ""


class LowCardinality(ClickHouseType):
    name: str = "LowCardinality"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, t: ClickHouseType) -> None:
        self.t = t

    def ddl(self) -> str:
        return f"{self.name}({self.t.ddl()})"

    def __repr__(self) -> str:
        return f"{self.name}({repr(self.t)})"


class MEDIUMBLOB(StaticClickHouseType):
    name: str = "MEDIUMBLOB"
    case_insensitive: int = 1
    alias_to: str = "String"


class MEDIUMINT(StaticClickHouseType):
    name: str = "MEDIUMINT"
    case_insensitive: int = 1
    alias_to: str = "Int32"


class MEDIUMINT_SIGNED(StaticClickHouseType):
    name: str = "MEDIUMINT SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int32"


class MEDIUMINT_UNSIGNED(StaticClickHouseType):
    name: str = "MEDIUMINT UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt32"


class MEDIUMTEXT(StaticClickHouseType):
    name: str = "MEDIUMTEXT"
    case_insensitive: int = 1
    alias_to: str = "String"


class Map(ClickHouseType):
    name: str = "Map"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, key_type: ClickHouseType, value_type: ClickHouseType) -> None:
        """Examples:

        Map(String(), UInt32()) -> Map(String, UInt32)
        """
        self.key_type = key_type
        self.value_type = value_type

    def ddl(self) -> str:
        return f"{self.name}({self.key_type.ddl()}, {self.value_type.ddl()})"

    def __repr__(self) -> str:
        return f"{self.name}({repr(self.key_type)}, {repr(self.value_type)})"


class MultiLineString(StaticClickHouseType):
    name: str = "MultiLineString"
    case_insensitive: int = 0
    alias_to: str = ""


class MultiPolygon(StaticClickHouseType):
    name: str = "MultiPolygon"
    case_insensitive: int = 0
    alias_to: str = ""


class NATIONAL_CHAR(StaticClickHouseType):
    name: str = "NATIONAL CHAR"
    case_insensitive: int = 1
    alias_to: str = "String"


class NATIONAL_CHAR_VARYING(StaticClickHouseType):
    name: str = "NATIONAL CHAR VARYING"
    case_insensitive: int = 1
    alias_to: str = "String"


class NATIONAL_CHARACTER(StaticClickHouseType):
    name: str = "NATIONAL CHARACTER"
    case_insensitive: int = 1
    alias_to: str = "String"


class NATIONAL_CHARACTER_LARGE_OBJECT(StaticClickHouseType):
    name: str = "NATIONAL CHARACTER LARGE OBJECT"
    case_insensitive: int = 1
    alias_to: str = "String"


class NATIONAL_CHARACTER_VARYING(StaticClickHouseType):
    name: str = "NATIONAL CHARACTER VARYING"
    case_insensitive: int = 1
    alias_to: str = "String"


class NCHAR(StaticClickHouseType):
    name: str = "NCHAR"
    case_insensitive: int = 1
    alias_to: str = "String"


class NCHAR_LARGE_OBJECT(StaticClickHouseType):
    name: str = "NCHAR LARGE OBJECT"
    case_insensitive: int = 1
    alias_to: str = "String"


class NCHAR_VARYING(StaticClickHouseType):
    name: str = "NCHAR VARYING"
    case_insensitive: int = 1
    alias_to: str = "String"


class NUMERIC(Decimal):
    name: str = "NUMERIC"
    case_insensitive: int = 1
    alias_to: str = "Decimal"


class NVARCHAR(StaticClickHouseType):
    name: str = "NVARCHAR"
    case_insensitive: int = 1
    alias_to: str = "String"


class Nested(ClickHouseType):
    name: str = "Nested"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, **columns: ClickHouseType) -> None:
        """Examples:

        Nested(id=UInt32(), name=String()) -> Nested(id UInt32, name String)
        """
        self.columns = columns

    def ddl(self) -> str:
        inner = ", ".join(f"{k} {v.ddl()}" for k, v in self.columns.items())
        return f"{self.name}({inner})"

    def __repr__(self) -> str:
        inner = ", ".join(f"{k}={repr(v)}" for k, v in self.columns.items())
        return f"{self.name}({inner})"


class Nothing(StaticClickHouseType):
    name: str = "Nothing"
    case_insensitive: int = 0
    alias_to: str = ""


class Nullable(ClickHouseType):
    name: str = "Nullable"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, t: ClickHouseType) -> None:
        self.t = t

    def ddl(self) -> str:
        return f"{self.name}({self.t.ddl()})"

    def __repr__(self) -> str:
        return f"{self.name}({repr(self.t)})"


class Object(ClickHouseType):
    name: str = "Object"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, kind: str = "json") -> None:
        """Deprecated feature.

        This feature is not production-ready and deprecated.
        """
        self.kind = kind

    def ddl(self) -> str:
        return f"{self.name}('{self.kind}')"

    def __repr__(self) -> str:
        return f"{self.name}('{self.kind}')"


class Point(StaticClickHouseType):
    name: str = "Point"
    case_insensitive: int = 0
    alias_to: str = ""


class Polygon(StaticClickHouseType):
    name: str = "Polygon"
    case_insensitive: int = 0
    alias_to: str = ""


class REAL(StaticClickHouseType):
    name: str = "REAL"
    case_insensitive: int = 1
    alias_to: str = "Float32"


class Ring(StaticClickHouseType):
    name: str = "Ring"
    case_insensitive: int = 0
    alias_to: str = ""


class SET(StaticClickHouseType):
    name: str = "SET"
    case_insensitive: int = 1
    alias_to: str = "UInt64"


class SIGNED(StaticClickHouseType):
    name: str = "SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int64"


class SINGLE(StaticClickHouseType):
    name: str = "SINGLE"
    case_insensitive: int = 1
    alias_to: str = "Float32"


class SMALLINT(StaticClickHouseType):
    name: str = "SMALLINT"
    case_insensitive: int = 1
    alias_to: str = "Int16"


class SMALLINT_SIGNED(StaticClickHouseType):
    name: str = "SMALLINT SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int16"


class SMALLINT_UNSIGNED(StaticClickHouseType):
    name: str = "SMALLINT UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt16"


class SimpleAggregateFunction(ClickHouseType):
    name: str = "SimpleAggregateFunction"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, agg_func: str, t: ClickHouseType) -> None:
        """Examples:

        SimpleAggregateFunction("sum", UInt32()) -> "SimpleAggregateFunction(sum, UInt32)"
        """
        self.agg_func = agg_func
        self.t = t

    def ddl(self) -> str:
        return f"{self.name}({self.agg_func}, {self.t.ddl()})"

    def __repr__(self) -> str:
        return f"{self.name}({self.agg_func!r}, {repr(self.t)})"


class String(StaticClickHouseType):
    name: str = "String"
    case_insensitive: int = 0
    alias_to: str = ""


class TEXT(StaticClickHouseType):
    name: str = "TEXT"
    case_insensitive: int = 1
    alias_to: str = "String"


class TIMESTAMP(StaticClickHouseType):
    name: str = "TIMESTAMP"
    case_insensitive: int = 1
    alias_to: str = "DateTime"


class TINYBLOB(StaticClickHouseType):
    name: str = "TINYBLOB"
    case_insensitive: int = 1
    alias_to: str = "String"


class TINYINT(StaticClickHouseType):
    name: str = "TINYINT"
    case_insensitive: int = 1
    alias_to: str = "Int8"


class TINYINT_SIGNED(StaticClickHouseType):
    name: str = "TINYINT SIGNED"
    case_insensitive: int = 1
    alias_to: str = "Int8"


class TINYINT_UNSIGNED(StaticClickHouseType):
    name: str = "TINYINT UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt8"


class TINYTEXT(StaticClickHouseType):
    name: str = "TINYBLOB"
    case_insensitive: int = 1
    alias_to: str = "String"


class Time(StaticClickHouseType):
    name: str = "Time"
    case_insensitive: int = 1
    alias_to: str = ""


class Time64(ClickHouseType):
    name: str = "Time64"
    case_insensitive: int = 1
    alias_to: str = ""

    def __init__(self, scale: int, timezone: str | None = None) -> None:
        self.scale = scale
        self.timezone = timezone

    def ddl(self) -> str:
        if self.timezone:
            return f"{self.name}({self.scale}, '{self.timezone}')"
        return f"{self.name}({self.scale})"

    def __repr__(self) -> str:
        if self.timezone:
            return f"{self.name}({self.scale}, {self.timezone!r})"
        return f"{self.name}({self.scale})"


class Tuple(ClickHouseType):
    name: str = "Tuple"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, *types: ClickHouseType) -> None:
        self.types = types

    def ddl(self) -> str:
        inner = ", ".join(t.ddl() for t in self.types)
        return f"{self.name}({inner})"

    def __repr__(self) -> str:
        inner = ", ".join(repr(t) for t in self.types)
        return f"{self.name}({inner})"


class UInt8(StaticClickHouseType):
    name: str = "UInt8"
    case_insensitive: int = 0
    alias_to: str = ""


class UInt16(StaticClickHouseType):
    name: str = "UInt16"
    case_insensitive: int = 0
    alias_to: str = ""


class UInt32(StaticClickHouseType):
    name: str = "UInt32"
    case_insensitive: int = 0
    alias_to: str = ""


class UInt64(StaticClickHouseType):
    name: str = "UInt64"
    case_insensitive: int = 0
    alias_to: str = ""


class UInt128(StaticClickHouseType):
    name: str = "UInt128"
    case_insensitive: int = 0
    alias_to: str = ""


class UInt256(StaticClickHouseType):
    name: str = "UInt256"
    case_insensitive: int = 0
    alias_to: str = ""


class UNSIGNED(StaticClickHouseType):
    name: str = "UNSIGNED"
    case_insensitive: int = 1
    alias_to: str = "UInt64"


class UUID(StaticClickHouseType):
    name: str = "UUID"
    case_insensitive: int = 0
    alias_to: str = ""


class VARBINARY(StaticClickHouseType):
    name: str = "VARBINARY"
    case_insensitive: int = 1
    alias_to: str = "String"


class VARCHAR(StaticClickHouseType):
    name: str = "VARCHAR"
    case_insensitive: int = 1
    alias_to: str = "String"


class VARCHAR2(StaticClickHouseType):
    name: str = "VARCHAR2"
    case_insensitive: int = 1
    alias_to: str = "String"


class Variant(ClickHouseType):
    name: str = "Variant"
    case_insensitive: int = 0
    alias_to: str = ""

    def __init__(self, *types: ClickHouseType) -> None:
        """Examples:

        Variant(String(), UInt32()) -> "Variant(String, UInt32)"
        """
        self.types = types

    def ddl(self) -> str:
        inner = ", ".join(t.ddl() for t in self.types)
        return f"{self.name}({inner})"

    def __repr__(self) -> str:
        inner = ", ".join(repr(t) for t in self.types)
        return f"{self.name}({inner})"


class YEAR(StaticClickHouseType):
    name: str = "YEAR"
    case_insensitive: int = 1
    alias_to: str = "UInt16"
