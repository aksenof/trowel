"""
All table engines from Click House:
select * from system.table_engines;
"""

from abc import ABC, abstractmethod
from typing import Any


class ClickHouseEngine(ABC):
    """
    Base class for all Click House table engines
    """
    name: str
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __repr__(self) -> str:
        return f"{self.name}()"

    def __str__(self) -> str:
        return self.ddl()

    @abstractmethod
    def ddl(self) -> str:
        raise NotImplementedError("Subclasses must implement `ddl()`")

    @staticmethod
    def format_dict_parameters(parameter_name: str, parameter_value: dict[str, Any] | None) -> str:
        if parameter_value:
            formatted_parameter_value = ", ".join(f"{k} = {v}" for k, v in parameter_value.items())
            return f"{parameter_name} {formatted_parameter_value}"
        return ""

    @staticmethod
    def format_tuple_parameters(parameter_name: str, parameter_value: tuple[str, ...]) -> str:
        formatted_parameter_value = ", ".join(parameter_value)
        return f"{parameter_name} ({formatted_parameter_value})"


class Settings:
    """
    Settings class for SETTINGS in table engines
    """
    def __init__(self, **kwargs: Any) -> None:
        self.parameters = kwargs.copy()


class FileBasedEngine(ClickHouseEngine):
    """
    Base class for all Click House File Based table engines
    """
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        file_path: str,
        file_format: str,
        settings: Settings | None = None,
    ):
        self.file_path = file_path
        self.file_format = file_format
        self.settings = settings

    def format_name(self) -> str:
        return f"{self.name}('{self.file_path}', '{self.file_format}')"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([f"{self.format_name()}"] + self.ddl_parameters())


class QueueEngine(ClickHouseEngine):
    """
    Base class for all Click House Queue table engines
    """
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(self, settings: Settings | None = None):
        self.settings = settings

    def format_name(self) -> str:
        return self.name

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([f"{self.format_name()}"] + self.ddl_parameters())


class MergeTree(ClickHouseEngine):
    """
    Base class for all Click House Merge Tree table engines
    """
    name: str = "MergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ):
        self.order_by = order_by
        self.partition_by = partition_by
        self.primary_key = primary_key
        self.sample_by = sample_by
        self.ttl = ttl
        self.settings = settings

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_sort_order:
            parameters.append(self.format_tuple_parameters("ORDER BY", self.order_by))

        if self.partition_by:
            parameters.append(self.format_tuple_parameters("PARTITION BY", self.partition_by))

        if self.primary_key:
            parameters.append(self.format_tuple_parameters("PRIMARY KEY", self.primary_key))

        if self.sample_by:
            parameters.append(self.format_tuple_parameters("SAMPLE BY", self.sample_by))

        if self.supports_ttl and self.ttl:
            parameters.append(f"TTL {self.ttl}")

        if self.supports_settings and self.settings and self.settings.parameters:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))

        return parameters

    def ddl(self) -> str:
        return "\n    ".join([f"{self.name}"] + self.ddl_parameters())


class ReplicatedMergeTree(MergeTree):
    """
    Base class for all Click House Replicated Merge Tree table engines
    """
    name: str = "ReplicatedMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True

    def __init__(
        self,
        zookeeper_path: str,
        replica_name: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ):
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.zookeeper_path = zookeeper_path
        self.replica_name = replica_name

    def ddl(self) -> str:
        return "\n    ".join([f"{self.name}('{self.zookeeper_path}', '{self.replica_name}')"] + self.ddl_parameters())


class AggregatingMergeTree(MergeTree):
    name: str = "AggregatingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True


class AzureBlobStorage(FileBasedEngine):
    name: str = "AzureBlobStorage"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class AzureQueue(QueueEngine):
    name: str = "AzureQueue"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class Buffer(ClickHouseEngine):
    name: str = "Buffer"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        database: str,
        table: str,
        num_layers: int,
        min_time: int,
        max_time: int,
        min_rows: int,
        max_rows: int,
        min_bytes: int,
        max_bytes: int,
    ):
        self.database = database
        self.table = table
        self.num_layers = num_layers
        self.min_time = min_time
        self.max_time = max_time
        self.min_rows = min_rows
        self.max_rows = max_rows
        self.min_bytes = min_bytes
        self.max_bytes = max_bytes

    def format_name_parameters(self) -> str:
        name_parameters = [
            f"'{self.database}'",
            f"'{self.table}'",
            str(self.num_layers),
            str(self.min_time),
            str(self.max_time),
            str(self.min_rows),
            str(self.max_rows),
            str(self.min_bytes),
            str(self.max_bytes),
        ]
        return ", ".join(name_parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl(self) -> str:
        return self.format_name()


class COSN(ClickHouseEngine):
    name: str = "COSN"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        bucket: str,
        path: str,
        file_format: str,
        compression: str | None = None,
        settings: Settings | None = None,
    ):
        self.bucket = bucket
        self.path = path
        self.file_format = file_format
        self.compression = compression
        self.settings = settings

    def format_name(self) -> str:
        parameters = [self.bucket, self.path, self.file_format]
        if self.compression:
            parameters.append(self.compression)
        formatted_parameters = ", ".join(f"'{parameter}'" for parameter in parameters)
        return f"{self.name}({formatted_parameters})"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class CoalescingMergeTree(MergeTree):
    name: str = "CoalescingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True


class CollapsingMergeTree(MergeTree):
    name: str = "CollapsingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        sign_column: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ) -> None:
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.sign_column = sign_column

    def ddl(self) -> str:
        return "\n    ".join([f"{self.name}({self.sign_column})"] + self.ddl_parameters())


class DeltaLake(ClickHouseEngine):
    """
    Base class for all Click House Delta Lake table engines
    """
    name: str = "DeltaLake"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        url: str,
        aws_access_key_id: str | None = None,
        aws_secret_access_key: str | None = None,
        settings: Settings | None = None,
    ):
        self.url = url
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
        self.settings = settings

    def format_name(self) -> str:
        if self.aws_access_key_id and self.aws_secret_access_key:
            return f"{self.name}('{self.url}', '{self.aws_access_key_id}', '{self.aws_secret_access_key}')"
        return f"{self.name}('{self.url}')"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class DeltaLakeAzure(DeltaLake):
    name: str = "DeltaLakeAzure"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class DeltaLakeLocal(DeltaLake):
    name: str = "DeltaLakeLocal"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class DeltaLakeS3(DeltaLake):
    name: str = "DeltaLakeS3"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class Dictionary(ClickHouseEngine):
    name: str = "Dictionary"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(self, dictionary_name: str):
        self.dictionary_name = dictionary_name

    def format_name(self) -> str:
        return f"{self.name}({self.dictionary_name})"

    def ddl(self) -> str:
        return self.format_name()


class Distributed(ClickHouseEngine):
    name: str = "Distributed"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        cluster_name: str,
        database_name: str,
        table_name: str,
        sharding_key: str | None = None,
        policy_name: str | None = None,
        settings: Settings | None = None,
    ):
        self.cluster_name = cluster_name
        self.database_name = database_name
        self.table_name = table_name
        self.sharding_key = sharding_key
        self.policy_name = policy_name
        self.settings = settings

    def format_name_parameters(self) -> str:
        name_parameters = [
            f"'{self.cluster_name}'",
            f"'{self.database_name}'",
            f"'{self.table_name}'",
        ]
        if self.sharding_key:
            name_parameters.append(self.sharding_key)
        if self.policy_name:
            name_parameters.append(self.policy_name)
        return ", ".join(name_parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class EmbeddedRocksDB(ClickHouseEngine):
    name: str = "EmbeddedRocksDB"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        ttl: str | None = None,
        rocksdb_dir: str | None = None,
        read_only: bool | None = None,
        primary_key: tuple[str, ...] | None = None,
        settings: Settings | None = None
    ):
        self.ttl = ttl
        self.rocksdb_dir = rocksdb_dir
        self.read_only = read_only
        self.primary_key = primary_key
        self.settings = settings

    def format_name_parameters(self) -> str:
        name_parameters = []
        if self.ttl:
            name_parameters.append(self.ttl)
        if self.rocksdb_dir:
            name_parameters.append(self.rocksdb_dir)
        if self.read_only:
            name_parameters.append("true")
        return ", ".join(name_parameters)

    def format_name(self) -> str:
        name_parameters = self.format_name_parameters()
        if name_parameters:
            return f"{self.name}({name_parameters})"
        return self.name

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.primary_key:
            parameters.append(self.format_tuple_parameters("PRIMARY KEY", self.primary_key))
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class Executable(ClickHouseEngine):
    name: str = "Executable"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        script_name: str,
        format_: str,
        input_query: str | None = None,
        settings: Settings | None = None,
    ):
        self.script_name = script_name
        self.format_ = format_
        self.input_query = input_query
        self.settings = settings

    def format_name_parameters(self) -> str:
        parameters = [f"'{self.script_name}'", f"'{self.format_}'"]
        if self.input_query:
            parameters.append(f"({self.input_query})")
        return ", ".join(parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class ExecutablePool(Executable):
    name: str = "ExecutablePool"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class File(FileBasedEngine):
    name: str = "File"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class FileLog(ClickHouseEngine):
    name: str = "FileLog"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(self, path_to_logs: str, format_name: str, settings: Settings | None = None):
        self.path_to_logs = path_to_logs
        self.format_name = format_name
        self.settings = settings

    def format_name_parameters(self) -> str:
        return f"'{self.path_to_logs}', '{self.format_name}'"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([f"{self.name}({self.format_name_parameters()})"] + self.ddl_parameters())


class FuzzJSON(ClickHouseEngine):
    name: str = "FuzzJSON"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class FuzzQuery(ClickHouseEngine):
    name: str = "FuzzQuery"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class GenerateRandom(ClickHouseEngine):
    name: str = "GenerateRandom"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(self, settings: Settings | None = None):
        self.settings = settings

    def format_name(self) -> str:
        return self.name

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class GraphiteMergeTree(MergeTree):
    name: str = "GraphiteMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        config_name: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ) -> None:
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.config_name = config_name

    def ddl(self) -> str:
        return "\n    ".join([f"{self.name}({self.config_name})"] + self.ddl_parameters())


class HDFS(FileBasedEngine):
    name: str = "HDFS"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class Hive(ClickHouseEngine):
    name: str = "Hive"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        metastore_url: str,  # thrift://host:port
        database: str,
        table: str,
        settings: Settings | None = None,
    ):
        self.metastore_url = metastore_url
        self.database = database
        self.table = table
        self.settings = settings

    def format_name_parameters(self) -> str:
        return f"'{self.metastore_url}', '{self.database}', '{self.table}'"

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class Hudi(ClickHouseEngine):
    name: str = "Hudi"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        url: str,
        aws_access_key_id: str | None = None,
        aws_secret_access_key: str | None = None,
    ):
        self.url = url
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key

    def format_name_parameters(self) -> str:
        parameters = [f"'{self.url}'"]
        if self.aws_access_key_id and self.aws_secret_access_key:
            parameters.append(f"'{self.aws_access_key_id}'")
            parameters.append(f"'{self.aws_secret_access_key}'")
        return ", ".join(parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl(self) -> str:
        return self.format_name()


class Iceberg(ClickHouseEngine):
    name: str = "Iceberg"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        url: str,
        format_: str,
        access_key_id: str | None = None,
        secret_access_key: str | None = None,
        session_token: str | None = None,
        compression: str | None = None,
        nosign: bool = False,
    ):
        self.url = url
        self.access_key_id = access_key_id
        self.secret_access_key = secret_access_key
        self.session_token = session_token
        self.format_ = format_
        self.compression = compression
        self.nosign = nosign

    def format_name_parameters(self) -> str:
        parameters = [f"'{self.url}'"]

        if self.nosign:
            parameters.append("NOSIGN")

        elif self.access_key_id and self.secret_access_key:
            parameters.extend([f"'{self.access_key_id}'", f"'{self.secret_access_key}'"])
            if self.session_token:
                parameters.append(f"'{self.session_token}'")

        parameters.append(f"{self.format_}")

        if self.compression:
            parameters.append(f"{self.compression}")

        return ", ".join(parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl(self) -> str:
        return self.format_name()


class IcebergAzure(ClickHouseEngine):
    name: str = "IcebergAzure"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        storage: str,
        container: str,
        blobpath: str,
        account_name: str | None = None,
        account_key: str | None = None,
        format_: str | None = None,
        compression: str | None = None,
    ):
        self.storage = storage
        self.container = container
        self.blobpath = blobpath
        self.account_name = account_name
        self.account_key = account_key
        self.format_ = format_
        self.compression = compression

    def format_name_parameters(self) -> str:
        parameters = [f"'{self.storage}'", f"'{self.container}'", f"'{self.blobpath}'"]

        if self.account_name and self.account_key:
            parameters.extend([f"'{self.account_name}'", f"'{self.account_key}'"])
        if self.format_:
            parameters.append(self.format_)
        if self.compression:
            parameters.append(self.compression)

        return ", ".join(parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl(self) -> str:
        return self.format_name()


class IcebergHDFS(ClickHouseEngine):
    name: str = "IcebergHDFS"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        path: str,
        format_: str | None = None,
        compression: str | None = None,
    ):
        self.path = path
        self.format_ = format_
        self.compression = compression

    def format_name_parameters(self) -> str:
        params = [f"'{self.path}'"]
        if self.format_:
            params.append(self.format_)
        if self.compression:
            params.append(self.compression)
        return ", ".join(params)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl(self) -> str:
        return self.format_name()


class IcebergLocal(IcebergHDFS):
    name: str = "IcebergLocal"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class IcebergS3(Iceberg):
    name: str = "IcebergS3"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class JDBC(ClickHouseEngine):
    name: str = "JDBC"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class Join(ClickHouseEngine):
    name: str = "Join"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class Kafka(QueueEngine):
    name: str = "Kafka"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class KeeperMap(ClickHouseEngine):
    name: str = "KeeperMap"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        root_path: str,
        primary_key_name: str,
        keys_limit: int | None = None,
    ):
        self.root_path = root_path
        self.primary_key_name = primary_key_name
        self.keys_limit = keys_limit

    def format_name_parameters(self) -> str:
        if self.keys_limit:
            return f"{self.root_path}, {self.keys_limit}"
        return self.root_path

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl_parameters(self) -> list[str]:
        return [f"PRIMARY KEY({self.primary_key_name})"]

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class LiveView(ClickHouseEngine):
    name: str = "LiveView"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class Log(ClickHouseEngine):
    name: str = "Log"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class Loop(ClickHouseEngine):
    name: str = "Loop"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class MaterializedPostgreSQL(ClickHouseEngine):
    name: str = "MaterializedPostgreSQL"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        address: str,  # host:port
        database: str,
        user: str,
        password: str,
        settings: Settings | None = None,
    ):
        self.address = address
        self.database = database
        self.user = user
        self.password = password
        self.settings = settings

    def format_name_parameters(self) -> str:
        name_parameters = [
            f"'{self.address}'",
            f"'{self.database}'",
            f"'{self.user}'",
            f"'{self.password}'",
        ]
        return ", ".join(name_parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class MaterializedView(ClickHouseEngine):
    name: str = "MaterializedView"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class Memory(ClickHouseEngine):
    name: str = "Memory"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def ddl(self) -> str:
        return self.name


class Merge(ClickHouseEngine):
    name: str = "Merge"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class MongoDB:
    name: str = "MongoDB"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        address: str,  # host:port
        database: str,
        collection: str,
        user: str,
        password: str,
        options: str | None = None,
        oid_columns: str | None = None,
    ):
        self.address = address
        self.database = database
        self.collection = collection
        self.user = user
        self.password = password
        self.options = options
        self.oid_columns = oid_columns

    def format_name_parameters(self) -> str:
        name_parameters = [
            f"'{self.address}'",
            f"'{self.database}'",
            f"'{self.user}'",
            f"'{self.password}'",
        ]
        if self.options:
            name_parameters.append(f"'{self.options}'")
        if self.options and self.oid_columns:
            name_parameters.append(f"'{self.oid_columns}'")
        return ", ".join(name_parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl(self) -> str:
        return self.format_name()


class MySQL(ClickHouseEngine):
    name: str = "MySQL"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        address: str,  # host:port
        database: str,
        table: str,
        user: str,
        password: str,
        settings: Settings | None = None,
    ):
        self.address = address
        self.database = database
        self.table = table
        self.user = user
        self.password = password
        self.settings = settings

    def format_name_parameters(self) -> str:
        name_parameters = [
            f"'{self.address}'",
            f"'{self.database}'",
            f"'{self.table}'",
            f"'{self.user}'",
            f"'{self.password}'",
        ]
        return ", ".join(name_parameters)

    def format_name(self) -> str:
        return f"{self.name}({self.format_name_parameters()})"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = []
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class NATS(QueueEngine):
    name: str = "NATS"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class NULL(ClickHouseEngine):
    name: str = "Null"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def ddl(self) -> str:
        return self.name


class ODBC:
    name: str = "ODBC"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class OSS(FileBasedEngine):
    name: str = "OSS"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class PostgreSQL:
    name: str = "PostgreSQL"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class RabbitMQ(QueueEngine):
    name: str = "RabbitMQ"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class Redis:
    name: str = "Redis"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True


class ReplacingMergeTree(MergeTree):
    name: str = "ReplacingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
        ver: str | None = None,
        is_deleted: str | None = None,
    ):
        if is_deleted and not ver:
            raise ValueError("Parameter 'is_deleted' can only be used when 'ver' is specified")
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.ver = ver
        self.is_deleted = is_deleted

    def format_name(self) -> str:
        if self.ver:
            if self.is_deleted:
                return f"{self.name}({self.ver}, {self.is_deleted})"
            return f"{self.name}({self.ver})"
        return f"{self.name}"

    def ddl(self) -> str:
        return "\n    ".join([f"{self.format_name()}"] + self.ddl_parameters())


class ReplicatedAggregatingMergeTree(ReplicatedMergeTree):
    name: str = "ReplicatedAggregatingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True


class ReplicatedCoalescingMergeTree(ReplicatedMergeTree):
    name: str = "ReplicatedCoalescingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True


class ReplicatedCollapsingMergeTree(ReplicatedMergeTree):
    name: str = "ReplicatedCollapsingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True

    def __init__(
        self,
        zookeeper_path: str,
        replica_name: str,
        sign_column: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ):
        super().__init__(
            zookeeper_path=zookeeper_path,
            replica_name=replica_name,
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.sign_column = sign_column

    def ddl(self) -> str:
        name_parameters = f"{self.name}('{self.zookeeper_path}', '{self.replica_name}', '{self.sign_column}')"
        return "\n    ".join([name_parameters] + self.ddl_parameters())


class ReplicatedGraphiteMergeTree(ReplicatedMergeTree):
    name: str = "ReplicatedGraphiteMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True

    def __init__(
        self,
        zookeeper_path: str,
        replica_name: str,
        config_name: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ):
        super().__init__(
            zookeeper_path=zookeeper_path,
            replica_name=replica_name,
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.config_name = config_name

    def ddl(self) -> str:
        name_parameters = f"{self.name}('{self.zookeeper_path}', '{self.replica_name}', '{self.config_name}')"
        return "\n    ".join([name_parameters] + self.ddl_parameters())


class ReplicatedReplacingMergeTree(ReplacingMergeTree):
    name: str = "ReplicatedReplacingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True

    def __init__(
        self,
        zookeeper_path: str,
        replica_name: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
        ver: str | None = None,
        is_deleted: str | None = None,
    ):
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
            ver=ver,
            is_deleted=is_deleted,
        )
        self.zookeeper_path = zookeeper_path
        self.replica_name = replica_name
        self.ver = ver
        self.is_deleted = is_deleted

    def format_name(self) -> str:
        name_parameters = [f"'{self.zookeeper_path}'", f"'{self.replica_name}'"]
        if self.ver:
            name_parameters.append(f"'{self.ver}'")
            if self.is_deleted:
                name_parameters.append(f"'{self.is_deleted}'")
        formatted_name_parameters = ", ".join(name_parameters)
        return f"{self.name}({formatted_name_parameters})"

    def ddl(self) -> str:
        return "\n    ".join([f"{self.format_name()}"] + self.ddl_parameters())


class ReplicatedSummingMergeTree(ReplicatedMergeTree):
    name: str = "ReplicatedSummingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True

    def __init__(
        self,
        zookeeper_path: str,
        replica_name: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
        columns_to_sum: tuple[str, ...] | None = None,
    ):
        super().__init__(
            zookeeper_path=zookeeper_path,
            replica_name=replica_name,
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.columns_to_sum = columns_to_sum

    def format_name(self) -> str:
        name_parameters = [f"'{self.zookeeper_path}'", f"'{self.replica_name}'"]
        if self.columns_to_sum:
            formatted_columns = ", ".join(self.columns_to_sum)
            name_parameters.append(f"({formatted_columns})")
        formatted_name_parameters = ", ".join(name_parameters)
        return f"{self.name}({formatted_name_parameters})"

    def ddl(self) -> str:
        return "\n    ".join([f"{self.format_name()}"] + self.ddl_parameters())


class ReplicatedVersionedCollapsingMergeTree(ReplicatedMergeTree):
    name: str = "ReplicatedVersionedCollapsingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = True
    supports_deduplication: bool = True
    supports_parallel_insert: bool = True

    def __init__(
        self,
        zookeeper_path: str,
        replica_name: str,
        sign_column: str,
        version_column: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ):
        super().__init__(
            zookeeper_path=zookeeper_path,
            replica_name=replica_name,
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.sign_column = sign_column
        self.version_column = version_column

    def format_name(self) -> str:
        name_parameters = [
            f"'{self.zookeeper_path}'",
            f"'{self.replica_name}'",
            self.sign_column,
            self.version_column,
        ]
        formatted_name_parameters = ", ".join(name_parameters)
        return f"{self.name}({formatted_name_parameters})"

    def ddl(self) -> str:
        return "\n    ".join([f"{self.format_name()}"] + self.ddl_parameters())


class S3(FileBasedEngine):
    name: str = "S3"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = True
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class S3Queue(QueueEngine):
    name: str = "S3Queue"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class SQLite:
    name: str = "SQLite"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class Set:
    name: str = "Set"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False


class StripeLog(ClickHouseEngine):
    name: str = "StripeLog"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class SummingMergeTree(MergeTree):
    name: str = "SummingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
        columns_to_sum: tuple[str, ...] | None = None,
    ):
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.columns_to_sum = columns_to_sum

    def format_name(self) -> str:
        if self.columns_to_sum:
            formatted_columns = ", ".join(self.columns_to_sum)
            return f"{self.name}({formatted_columns})"
        return f"{self.name}()"

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())


class TimeSeries(ClickHouseEngine):
    name: str = "TimeSeries"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class TinyLog(ClickHouseEngine):
    name: str = "TinyLog"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class URL(ClickHouseEngine):
    name: str = "URL"
    supports_settings: bool = True
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        url: str,
        format_: str,
        compression_method: str | None = None,
    ):
        self.url = url
        self.format_ = format_
        self.compression_method = compression_method

    def format_name(self) -> str:
        name_parameters = [f"'{self.url}'", self.format_]
        if self.compression_method:
            name_parameters.append(self.compression_method)
        formatted_name_parameters = ", ".join(name_parameters)
        return f"{self.name}({formatted_name_parameters})"

    def ddl(self) -> str:
        return self.format_name()


class VersionedCollapsingMergeTree(MergeTree):
    name: str = "VersionedCollapsingMergeTree"
    supports_settings: bool = True
    supports_skipping_indices: bool = True
    supports_projections: bool = True
    supports_sort_order: bool = True
    supports_ttl: bool = True
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = True

    def __init__(
        self,
        sign_column: str,
        version_column: str,
        order_by: tuple[str, ...],
        partition_by: tuple[str, ...] | None = None,
        primary_key: tuple[str, ...] | None = None,
        sample_by: tuple[str, ...] | None = None,
        ttl: str | None = None,
        settings: Settings | None = None,
    ):
        if not sign_column or not version_column:
            raise ValueError("Both 'sign_column' and 'version_column' are required for VersionedCollapsingMergeTree")
        super().__init__(
            order_by=order_by,
            partition_by=partition_by,
            primary_key=primary_key,
            sample_by=sample_by,
            ttl=ttl,
            settings=settings,
        )
        self.sign_column = sign_column
        self.version_column = version_column

    def ddl(self) -> str:
        name_parameters = f"{self.name}({self.sign_column}, {self.version_column})"
        return "\n    ".join([name_parameters] + self.ddl_parameters())


class View(ClickHouseEngine):
    name: str = "View"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def ddl(self) -> str:
        return self.name


class WindowView(ClickHouseEngine):
    name: str = "WindowView"
    supports_settings: bool = False
    supports_skipping_indices: bool = False
    supports_projections: bool = False
    supports_sort_order: bool = False
    supports_ttl: bool = False
    supports_replication: bool = False
    supports_deduplication: bool = False
    supports_parallel_insert: bool = False

    def __init__(
        self,
        watermark: str,
        window: str,
        settings: Settings | None = None,
    ):
        self.watermark = watermark
        self.window = window
        self.settings = settings

    def format_name(self) -> str:
        return f"{self.name}()"

    def ddl_parameters(self) -> list[str]:
        parameters: list[str] = [
            f"WATERMARK = '{self.watermark}'",
            f"WINDOW = {self.window}",
        ]
        if self.supports_settings and self.settings:
            parameters.append(self.format_dict_parameters("SETTINGS", self.settings.parameters))
        return parameters

    def ddl(self) -> str:
        return "\n    ".join([self.format_name()] + self.ddl_parameters())
