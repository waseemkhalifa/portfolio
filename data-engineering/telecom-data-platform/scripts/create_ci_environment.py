
import os
from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CI_DATA_ROOT = PROJECT_ROOT / "data" / "ci" / "silver"

CUSTOMER_PATH = CI_DATA_ROOT / "customer_events"
BILLING_PATH = CI_DATA_ROOT / "billing_events"
NETWORK_PATH = CI_DATA_ROOT / "network_events"

DATABASE_PATH = Path(
    os.environ.get(
        "CI_DUCKDB_PATH",
        str(PROJECT_ROOT / "ci.duckdb"),
    )
)


def create_directories() -> None:
    CUSTOMER_PATH.mkdir(parents=True, exist_ok=True)
    BILLING_PATH.mkdir(parents=True, exist_ok=True)
    NETWORK_PATH.mkdir(parents=True, exist_ok=True)


def create_customer_events(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    output_file = CUSTOMER_PATH / "customer_events.parquet"

    connection.execute(
        f"""
        COPY (
            SELECT
                'customer-001'::VARCHAR AS event_id,
                1001::INTEGER AS customer_id,
                'SIGNUP'::VARCHAR AS event_type,
                '2026-01-01 10:00:00'::VARCHAR AS event_timestamp,
                'WEBSITE'::VARCHAR AS channel,
                'Unlimited'::VARCHAR AS package_name,
                42.99::DOUBLE AS monthly_charge,
                12::INTEGER AS contract_length_months,
                NULL::VARCHAR AS old_package,
                NULL::VARCHAR AS new_package,
                NULL::DOUBLE AS monthly_charge_increase,
                NULL::DOUBLE AS monthly_charge_decrease,
                NULL::VARCHAR AS add_on_name,
                NULL::DOUBLE AS add_on_cost,
                NULL::DOUBLE AS renewal_discount,
                NULL::VARCHAR AS case_type,
                NULL::BOOLEAN AS resolved_first_contact,
                NULL::VARCHAR AS churn_reason

            UNION ALL

            SELECT
                'customer-002',
                1002,
                'PACKAGE_UPGRADE',
                '2026-01-02 11:00:00',
                'MOBILE_APP',
                NULL,
                NULL,
                NULL,
                'Basic',
                'Unlimited',
                15.00,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'customer-003',
                1003,
                'CUSTOMER_CHURN',
                '2026-01-03 12:00:00',
                'WEBSITE',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                'PRICE_INCREASE'
        )
        TO '{output_file.as_posix()}'
        (
            FORMAT PARQUET,
            OVERWRITE_OR_IGNORE TRUE
        )
        """
    )


def create_billing_events(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    output_file = BILLING_PATH / "billing_events.parquet"

    connection.execute(
        f"""
        COPY (
            SELECT
                'billing-001'::VARCHAR AS event_id,
                1001::INTEGER AS customer_id,
                5001::INTEGER AS billing_account_id,
                'INVOICE_GENERATED'::VARCHAR AS event_type,
                '2026-01-05 09:00:00'::VARCHAR AS event_timestamp,
                'GBP'::VARCHAR AS currency,
                'INV-001'::VARCHAR AS bill_id,
                42.99::DOUBLE AS bill_amount,
                '2026-01'::VARCHAR AS bill_period,
                '2026-01-20'::VARCHAR AS due_date,
                NULL::DOUBLE AS payment_amount,
                NULL::VARCHAR AS payment_method,
                NULL::DOUBLE AS attempted_amount,
                NULL::VARCHAR AS failure_reason,
                NULL::VARCHAR AS bank_name,
                NULL::VARCHAR AS mandate_id,
                NULL::VARCHAR AS cancellation_reason,
                NULL::DOUBLE AS refund_amount,
                NULL::VARCHAR AS refund_reason,
                NULL::INTEGER AS days_overdue,
                NULL::DOUBLE AS outstanding_balance

            UNION ALL

            SELECT
                'billing-002',
                1001,
                5001,
                'PAYMENT_RECEIVED',
                '2026-01-06 09:00:00',
                'GBP',
                NULL,
                NULL,
                NULL,
                NULL,
                42.99,
                'DIRECT_DEBIT',
                NULL,
                NULL,
                'Barclays',
                'MANDATE-001',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'billing-003',
                1002,
                5002,
                'PAYMENT_FAILED',
                '2026-01-07 09:00:00',
                'GBP',
                'INV-002',
                55.00,
                '2026-01',
                '2026-01-22',
                NULL,
                NULL,
                55.00,
                'INSUFFICIENT_FUNDS',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'billing-004',
                1003,
                5003,
                'DIRECT_DEBIT_CANCELLED',
                '2026-01-08 09:00:00',
                'GBP',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                'MANDATE-003',
                'CUSTOMER_REQUEST',
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'billing-005',
                1001,
                5001,
                'REFUND_ISSUED',
                '2026-01-09 09:00:00',
                'GBP',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                10.00,
                'SERVICE_CREDIT',
                NULL,
                NULL

            UNION ALL

            SELECT
                'billing-006',
                1002,
                5002,
                'LATE_PAYMENT',
                '2026-01-25 09:00:00',
                'GBP',
                'INV-002',
                55.00,
                '2026-01',
                '2026-01-22',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                3,
                55.00
        )
        TO '{output_file.as_posix()}'
        (
            FORMAT PARQUET,
            OVERWRITE_OR_IGNORE TRUE
        )
        """
    )


def create_network_events(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    output_file = NETWORK_PATH / "network_events.parquet"

    connection.execute(
        f"""
        COPY (
            SELECT
                'network-001'::VARCHAR AS event_id,
                1001::INTEGER AS customer_id,
                'CALL_COMPLETED'::VARCHAR AS event_type,
                'NORTH_WEST'::VARCHAR AS region,
                '4G'::VARCHAR AS network_type,
                '2026-01-07 14:00:00'::VARCHAR AS event_timestamp,
                180::INTEGER AS call_duration_seconds,
                NULL::INTEGER AS signal_strength,
                NULL::DOUBLE AS data_used_mb,
                NULL::INTEGER AS session_duration_minutes,
                NULL::INTEGER AS message_count,
                NULL::INTEGER AS affected_customers,
                NULL::INTEGER AS outage_duration_minutes,
                NULL::VARCHAR AS country,
                NULL::DOUBLE AS download_speed_mbps,
                NULL::DOUBLE AS upload_speed_mbps,
                NULL::INTEGER AS latency_ms

            UNION ALL

            SELECT
                'network-002',
                1002,
                'DROPPED_CALL',
                'NORTH_WEST',
                '4G',
                '2026-01-07 15:00:00',
                NULL,
                -110,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'network-003',
                1001,
                'DATA_SESSION_ENDED',
                'NORTH_WEST',
                '5G',
                '2026-01-08 10:00:00',
                NULL,
                NULL,
                250.50,
                45,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'network-004',
                1003,
                'SMS_SENT',
                'LONDON',
                '4G',
                '2026-01-08 11:00:00',
                NULL,
                NULL,
                NULL,
                NULL,
                5,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'network-005',
                1002,
                'NETWORK_OUTAGE',
                'NORTH_WEST',
                '5G',
                '2026-01-09 08:00:00',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                250,
                60,
                NULL,
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'network-006',
                1001,
                'ROAMING_SESSION',
                'EUROPE',
                '4G',
                '2026-01-10 12:00:00',
                NULL,
                NULL,
                150.75,
                30,
                NULL,
                NULL,
                NULL,
                'FRANCE',
                NULL,
                NULL,
                NULL

            UNION ALL

            SELECT
                'network-007',
                1003,
                'SPEED_TEST',
                'LONDON',
                '5G',
                '2026-01-11 13:00:00',
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                NULL,
                250.50,
                45.25,
                18
        )
        TO '{output_file.as_posix()}'
        (
            FORMAT PARQUET,
            OVERWRITE_OR_IGNORE TRUE
        )
        """
    )


def create_source_views(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    connection.execute("CREATE SCHEMA IF NOT EXISTS silver")

    connection.execute(
        f"""
        CREATE OR REPLACE VIEW silver.customer_events AS
        SELECT *
        FROM read_parquet('{CUSTOMER_PATH.as_posix()}/*.parquet')
        """
    )

    connection.execute(
        f"""
        CREATE OR REPLACE VIEW silver.billing_events AS
        SELECT *
        FROM read_parquet('{BILLING_PATH.as_posix()}/*.parquet')
        """
    )

    connection.execute(
        f"""
        CREATE OR REPLACE VIEW silver.network_events AS
        SELECT *
        FROM read_parquet('{NETWORK_PATH.as_posix()}/*.parquet')
        """
    )


def validate_environment(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    expected_counts = {
        "silver.customer_events": 3,
        "silver.billing_events": 6,
        "silver.network_events": 7,
    }

    for table_name, expected_count in expected_counts.items():
        actual_count = connection.execute(
            f"SELECT COUNT(*) FROM {table_name}"
        ).fetchone()[0]

        if actual_count != expected_count:
            raise RuntimeError(
                f"{table_name} contains {actual_count} rows; "
                f"expected {expected_count}"
            )

        print(f"{table_name}: {actual_count} rows")


def main() -> None:
    create_directories()

    connection = duckdb.connect(str(DATABASE_PATH))

    try:
        create_customer_events(connection)
        create_billing_events(connection)
        create_network_events(connection)

        create_source_views(connection)
        validate_environment(connection)

    finally:
        connection.close()

    print(f"CI DuckDB database created at: {DATABASE_PATH}")


if __name__ == "__main__":
    main()
