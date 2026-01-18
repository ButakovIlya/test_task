from dependency_injector import containers, providers

from payouts.application.use_cases.create_payout import CreatePayoutUseCase
from payouts.application.use_cases.delete_payout import DeletePayoutUseCase
from payouts.application.use_cases.get_payout import GetPayoutUseCase
from payouts.application.use_cases.list_payouts import ListPayoutsUseCase
from payouts.application.use_cases.update_payout import UpdatePayoutStatusUseCase
from payouts.infrastructure.orm.repositories import DjangoPayoutRepository


class Container(containers.DeclarativeContainer):
    payout_repository = providers.Factory(DjangoPayoutRepository)

    create_payout_use_case = providers.Factory(
        CreatePayoutUseCase,
        repo=payout_repository,
    )
    update_payout_status_use_case = providers.Factory(
        UpdatePayoutStatusUseCase,
        repo=payout_repository,
    )
    delete_payout_use_case = providers.Factory(
        DeletePayoutUseCase,
        repo=payout_repository,
    )
    get_payout_use_case = providers.Factory(
        GetPayoutUseCase,
        repo=payout_repository,
    )
    list_payouts_use_case = providers.Factory(
        ListPayoutsUseCase,
        repo=payout_repository,
    )


container = Container()
