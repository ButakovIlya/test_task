from uuid import UUID

from dependency_injector.wiring import Provide, inject
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.request import Request
from rest_framework.response import Response

from payouts.application.dtos import CreatePayoutCommand, UpdatePayoutStatusCommand
from payouts.application.use_cases.create_payout import CreatePayoutUseCase
from payouts.application.use_cases.delete_payout import DeletePayoutUseCase
from payouts.application.use_cases.get_payout import GetPayoutUseCase
from payouts.application.use_cases.list_payouts import ListPayoutsUseCase
from payouts.application.use_cases.update_payout import UpdatePayoutStatusUseCase
from payouts.container import Container
from payouts.domain.enums import PayoutStatus
from payouts.domain.errors import (
    DomainError,
    IdempotencyConflictError,
    NotFoundError,
    StatusTransitionError,
    ValidationError,
)

from .serializers import PayoutCreateSerializer, PayoutReadSerializer, PayoutStatusPatchSerializer


class PayoutViewSet(viewsets.ViewSet):
    """HTTP-адаптер (presentation слой).

    DRF здесь отвечает только за:
    - валидацию входных данных на транспортном уровне (serializer)
    - маппинг ошибок в HTTP-статусы
    - вызов application-слоя (юзкейсов)
    """

    @extend_schema(responses={200: PayoutReadSerializer(many=True)})
    @inject
    def list(
        self,
        request: Request,
        uc: ListPayoutsUseCase = Provide[Container.list_payouts_use_case],
    ) -> Response:
        payouts = uc.execute()
        return Response(PayoutReadSerializer(payouts, many=True).data)

    @extend_schema(
        responses={
            200: PayoutReadSerializer,
            404: {"type": "object", "properties": {"detail": {"type": "string"}}},
        }
    )
    @inject
    def retrieve(
        self,
        request: Request,
        pk: str | None = None,
        uc: GetPayoutUseCase = Provide[Container.get_payout_use_case],
    ) -> Response:
        try:
            payout = uc.execute(UUID(pk))
        except NotFoundError:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(PayoutReadSerializer(payout).data)

    @extend_schema(
        request=PayoutCreateSerializer,
        responses={
            201: PayoutReadSerializer,
            400: {"type": "object", "properties": {"detail": {"type": "string"}}},
            409: {"type": "object", "properties": {"detail": {"type": "string"}}},
        },
    )
    @inject
    def create(
        self,
        request: Request,
        uc: CreatePayoutUseCase = Provide[Container.create_payout_use_case],
    ) -> Response:
        ser = PayoutCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        idempotency_key = request.headers.get("Idempotency-Key")

        cmd = CreatePayoutCommand(
            amount=str(ser.validated_data["amount"]),
            currency=ser.validated_data["currency"],
            recipient_details=ser.validated_data["recipient_details"],
            description=ser.validated_data.get("description"),
            idempotency_key=idempotency_key,
        )

        try:
            payout = uc.execute(cmd)
        except IdempotencyConflictError as e:
            return Response({"detail": str(e)}, status=status.HTTP_409_CONFLICT)
        except ValidationError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(PayoutReadSerializer(payout).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        request=PayoutStatusPatchSerializer,
        responses={
            200: PayoutReadSerializer,
            404: {"type": "object", "properties": {"detail": {"type": "string"}}},
            409: {"type": "object", "properties": {"detail": {"type": "string"}}},
        },
    )
    @inject
    def partial_update(
        self,
        request: Request,
        pk: str | None = None,
        uc: UpdatePayoutStatusUseCase = Provide[Container.update_payout_status_use_case],
    ) -> Response:
        ser = PayoutStatusPatchSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        new_status = PayoutStatus(ser.validated_data["status"])

        try:
            payout = uc.execute(UpdatePayoutStatusCommand(payout_id=UUID(pk), status=new_status))
        except NotFoundError:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        except StatusTransitionError as e:
            return Response({"detail": str(e)}, status=status.HTTP_409_CONFLICT)
        except DomainError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(PayoutReadSerializer(payout).data)

    @extend_schema(responses={204: None})
    @inject
    def destroy(
        self,
        request: Request,
        pk: str | None = None,
        uc: DeletePayoutUseCase = Provide[Container.delete_payout_use_case],
    ) -> Response:
        try:
            uc.execute(UUID(pk))
        except NotFoundError:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
