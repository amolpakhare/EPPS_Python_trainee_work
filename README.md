https://mail.epps-erp.in/#1
https://repo.epps-erp.in/
import json
from sqlalchemy import and_
from sqlalchemy.orm import Session, aliased
from typing import List, Tuple
from fastapi import HTTPException
from erp_lib.common_utils.configure_logging import LoggingConfig
from erp_lib.db.query_utils.utils.query_utility import get_all
from erp_lib.db.transaction_manager.perform_transaction_primary_decorator import (
    perform_transaction,
)

from erp_lib.db.admin.procedure.func_get_tran_upd_data.utility.utility import (
    generate_tran_or_doc_number,
)
from erp_lib.db.admin.procedure.function_get_document_number.model.function_get_document_number_model import (
    ErpAdminMakeDocumentNumberModel,
)
from app.master.dry_dock_undock_hdr.transformer.dry_dock_undock_hdr_transformer import (
    get_dry_dock_undock_hdr_data_transformer,
    get_ti_undock_dtl_data_transformer,
)
from erp_drydock.db.drydock.master.models.dry_dock_undock_hdr_model import (
    DrydckUndockHdrModel,
)
from erp_drydock.db.drydock.master.models.dry_dock_ti_undock_dtl_model import (
    TiUndockParamDtlModel,
)
from erp_drydock.db.drydock.master.schemas.dry_dock_undock_hdr_schema import (
    DrydckUndockHdrCreateSchema,
    DrydckUndockHdrUpdateSchema,
)
from erp_drydock.db.drydock.master.schemas.dry_dock_ti_undock_dtl_schema import (
    TiUndockParamDtlCreateSchema,
    TiUndockParamDtlUpdateSchema,
)
from app.master.dry_dock_undock_hdr.schema.dry_dock_undock_hdr_schema import (
    DrydckUndockHdrRequestSchema,
    TiUndockParamDtlRequestSchema,
)
from erp_lib.db.admin.masters.models.admin_ti_param_lnk_model import TiParamLnkModel
from erp_lib.db.admin.masters.models.admin_ship_mst_model import ShipMstModel
from erp_drydock.db.drydock.master.models.dry_dock_mst_model import DryDockMstModel
from erp_lib.db.admin.masters.models.admin_role_master_model import AdminRoleMasterModel
from erp_lib.db.admin.masters.models.admin_stage_mst_model import AdminStageMasterModel
from erp_lib.db.admin.masters.models.admin_employee_master_enc_model import (
    AdminEmployeeMasterEncModel,
)
from erp_rpp.db.rpp.master.models.rpp_work_order_header_model import (
    RppWorkOrderHeaderModel,
)

logging_config_obj = LoggingConfig(__name__)
logger = logging_config_obj.get_logger()


@perform_transaction
def get_dry_dock_undock_hdr_data_service(
    db: Session, body: DrydckUndockHdrRequestSchema
) -> Tuple[List[dict], int]:
    # query = db.query(DrydckUndockHdrModel)
    CreatorRole = aliased(AdminRoleMasterModel)
    NextUpdatorRole = aliased(AdminRoleMasterModel)
    query = (
        db.query(
            DrydckUndockHdrModel,
            ShipMstModel.ship_name,
            DryDockMstModel.dry_dock_name,
            AdminEmployeeMasterEncModel.employee_full_name,
            NextUpdatorRole.role_display_name.label("next_updator_role_name"),
            AdminStageMasterModel.stage_desc,
            RppWorkOrderHeaderModel.transaction_number.label("wo_transaction_number"),
        )
        .join(
            ShipMstModel,
            and_(
                DrydckUndockHdrModel.comp_cd == ShipMstModel.company_code,
                DrydckUndockHdrModel.ship_cd == ShipMstModel.ship_code,
            ),
        )
        .join(
            DryDockMstModel,
            and_(
                DrydckUndockHdrModel.comp_cd == DryDockMstModel.comp_cd,
                DrydckUndockHdrModel.div_cd == DryDockMstModel.div_cd,
                DrydckUndockHdrModel.dry_dock_cd == DryDockMstModel.dry_dock_cd,
            ),
        )
        .join(
            AdminEmployeeMasterEncModel,
            and_(
                AdminEmployeeMasterEncModel.company_code
                == DrydckUndockHdrModel.comp_cd,
                AdminEmployeeMasterEncModel.division_code
                == DrydckUndockHdrModel.div_cd,
                AdminEmployeeMasterEncModel.employee_code
                == DrydckUndockHdrModel.created_by,
            ),
        )
        .join(
            NextUpdatorRole,
            and_(
                NextUpdatorRole.company_code == DrydckUndockHdrModel.comp_cd,
                NextUpdatorRole.division_code == DrydckUndockHdrModel.div_cd,
                NextUpdatorRole.role_code == DrydckUndockHdrModel.next_updator_role,
            ),
            isouter=True,
        )
        .join(
            AdminStageMasterModel,
            and_(
                AdminStageMasterModel.company_code == DrydckUndockHdrModel.comp_cd,
                AdminStageMasterModel.stage_code
                == DrydckUndockHdrModel.transaction_stage,
                AdminStageMasterModel.ti_code == "DRY_DCK_UNDCK",
            ),
        )
        .join(
            RppWorkOrderHeaderModel,
            and_(
                DrydckUndockHdrModel.comp_cd == RppWorkOrderHeaderModel.company_code,
                DrydckUndockHdrModel.div_cd == RppWorkOrderHeaderModel.division_code,
                DrydckUndockHdrModel.wo_hdr_sr_no
                == RppWorkOrderHeaderModel.work_order_header_serial_number,
            ),
        )
    )

    filters = []
    for field_name, value in body.model_dump().items():
        if value is not None and hasattr(DrydckUndockHdrModel, field_name):
            model_field = getattr(DrydckUndockHdrModel, field_name)
            filters.append(model_field == value)

    if filters:
        query = query.filter(and_(*filters))

    response_data, total_records = get_all(
        query=query, request=body, model=DrydckUndockHdrModel
    )

    if total_records == 0:
        return []

    logger.debug(f"Query Result: {response_data}")

    pagination = body.pagination
    if pagination:
        pagination.total_records = total_records

    return get_dry_dock_undock_hdr_data_transformer(response_data)


@perform_transaction
def post_dry_dock_undock_hdr_data_service(
    db: Session, body: DrydckUndockHdrCreateSchema
):
    dataList = []

    table_id = (
        db.query(ErpAdminMakeDocumentNumberModel.table_id)
        .filter(ErpAdminMakeDocumentNumberModel.table_id == "erp_dry.drydck_undock_hdr")
        .first()
    )
    column_id = (
        db.query(ErpAdminMakeDocumentNumberModel.column_id)
        .filter(ErpAdminMakeDocumentNumberModel.column_id == "tran_no")
        .first()
    )

    generate_tran_or_doc_number(db, body, table_id.table_id, column_id.column_id)

    db_details = DrydckUndockHdrModel(
        **body.dict(exclude="transaction_fields" "drydck_undock_hdr_sr_no")
    )
    db.add(db_details)
    db.flush()

    dataList.append(
        json.loads(DrydckUndockHdrCreateSchema.from_orm(db_details).model_dump_json())
    )

    return dataList


# PUT
def fetch_existing_undock_hdr_service(db: Session, header_id: int):

    logger.debug(f"Fetching existing header with id {header_id}")
    db_header = (
        db.query(DrydckUndockHdrModel)
        .filter(DrydckUndockHdrModel.drydck_undock_hdr_sr_no == header_id)
        .one_or_none()
    )
    if db_header is None:
        logger.error(f"Header with id {header_id} not found")
        raise HTTPException(status_code=404, detail="undock_hdr not found")
    return db_header


def update_for_undock_hdr_service(db_header, update_header_data):
    logger.debug(f"Updating header with new values: {update_header_data}")
    for key, value in update_header_data.dict(exclude={}, exclude_unset=True).items():
        setattr(db_header, key, value)


@perform_transaction
def put_undock_hdr_data_service(db: Session, body: DrydckUndockHdrUpdateSchema):
    dataList = []
    logger.debug(f"Starting for undock_hdr: {body}")
    db_header = fetch_existing_undock_hdr_service(db, body.drydck_undock_hdr_sr_no)

    if body.transaction_stage in [20, 30]:
        table_id = (
            db.query(ErpAdminMakeDocumentNumberModel.table_id)
            .filter(
                ErpAdminMakeDocumentNumberModel.table_id == "erp_dry.drydck_undock_hdr"
            )
            .first()
        )
        column_id = (
            db.query(ErpAdminMakeDocumentNumberModel.column_id)
            .filter(ErpAdminMakeDocumentNumberModel.column_id == "tran_doc_no")
            .first()
        )

        generate_tran_or_doc_number(db, body, table_id.table_id, column_id.column_id)

    update_for_undock_hdr_service(db_header, body)

    db.flush()
    logger.debug(f"Update completed for header: {db_header}")
    dataList.append(
        json.loads(DrydckUndockHdrUpdateSchema.from_orm(db_header).model_dump_json())
    )
    return dataList


##Ti_param_undock_dtl


@perform_transaction


# Master and Trasaction
def get_ti_undock_dtl_data_service(
    db: Session, body: TiUndockParamDtlRequestSchema
) -> Tuple[List[dict], int]:
    query = db.query(
        TiUndockParamDtlModel,
        TiParamLnkModel.param_name,
        TiParamLnkModel.param_seq,
        TiParamLnkModel.print_name,
        TiParamLnkModel.default_yn,
    ).join(
        TiParamLnkModel,
        and_(
            TiUndockParamDtlModel.comp_cd == TiParamLnkModel.comp_cd,
            TiUndockParamDtlModel.div_cd == TiParamLnkModel.div_cd,
            TiUndockParamDtlModel.ti_prm_sr_no == TiParamLnkModel.ti_prm_sr_no,
        ),
    )
    filters = []
    for field_name, value in body.model_dump().items():
        if value is not None and hasattr(TiUndockParamDtlModel, field_name):
            model_field = getattr(TiUndockParamDtlModel, field_name)
            filters.append(model_field == value)

    if filters:
        query = query.filter(and_(*filters))

    response_data, total_records = get_all(
        query=query, request=body, model=TiUndockParamDtlModel
    )

    if total_records == 0:
        return []

    logger.debug(f"Query Result: {response_data}")

    pagination = body.pagination
    if pagination:
        pagination.total_records = total_records

    return get_ti_undock_dtl_data_transformer(response_data)


# Ti_param_post
@perform_transaction
def post_ti_undock_dtl_data_service(
    db: Session, body: List[TiUndockParamDtlCreateSchema]
):
    dataList = []

    for data in body:
        db_details = TiUndockParamDtlModel(**data.dict(exclude="para_undck_dtl_sr_no"))
        db.add(db_details)
        db.flush()

        dataList.append(
            json.loads(
                TiUndockParamDtlCreateSchema.from_orm(db_details).model_dump_json()
            )
        )

    return dataList


# Ti_param_put
def fetch_existing_ti_undock_param_detail_service(db: Session, header_id: int):

    logger.debug(f"Fetching existing header with id {header_id}")
    db_header = (
        db.query(TiUndockParamDtlModel)
        .filter(TiUndockParamDtlModel.para_undck_dtl_sr_no == header_id)
        .one_or_none()
    )
    if db_header is None:
        logger.error(f"Header with id {header_id} not found")
        raise HTTPException(status_code=404, detail="ti_undock_param_detail not found")
    return db_header


def update_for_ti_undock_param_detail_service(db_header, update_header_data):
    logger.debug(f"Updating header with new values: {update_header_data}")
    for key, value in update_header_data.dict(exclude={}, exclude_unset=True).items():
        setattr(db_header, key, value)


@perform_transaction
def put_ti_undock_param_detail_data_service(
    db: Session, body: List[TiUndockParamDtlUpdateSchema]
):
    dataList = []

    for data in body:
        logger.debug(f"Starting for ti_undock_param_detail: {data}")
        db_header = fetch_existing_ti_undock_param_detail_service(
            db, data.para_undck_dtl_sr_no
        )
        update_for_ti_undock_param_detail_service(db_header, data)

        db.flush()
        logger.debug(f"Update completed for header: {db_header}")
        dataList.append(
            json.loads(
                TiUndockParamDtlUpdateSchema.from_orm(db_header).model_dump_json()
            )
        )
    return dataList
