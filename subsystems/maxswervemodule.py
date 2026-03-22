#
# Copyright (c) FIRST and other WPILib contributors.
# Open Source Software; you can modify and/or share it under the terms of
# the WPILib BSD license file in the root directory of this project.
#

import rev
from rev import (
    SparkMax,
    SparkFlex,
    SparkMaxConfig,
    SparkFlexConfig,
    ResetMode,
    PersistMode,
)
from wpimath.geometry import Rotation2d
from wpimath.kinematics import SwerveModuleState, SwerveModulePosition

from constants import ModuleConstants


class MAXSwerveModule:
    def __init__(
        self, drivingCANId: int, turningCANId: int, chassisAngularOffset: float
    ) -> None:
        """Constructs a MAXSwerveModule and configures the driving and turning motor,
        encoder, and PID controller.
        """

        self.chassisAngularOffset = 0.0
        self.desiredState = SwerveModuleState(0.0, Rotation2d())

        # Drive motor = NEO Vortex on SPARK Flex
        self.drivingSparkFlex = SparkFlex(
            drivingCANId, rev.SparkLowLevel.MotorType.kBrushless
        )

        # Turn motor = NEO 550 on SPARK MAX
        self.turningSparkMax = SparkMax(
            turningCANId, rev.SparkLowLevel.MotorType.kBrushless
        )

        self.drivingConfig = SparkFlexConfig()
        self.turningConfig = SparkMaxConfig()

        # Encoders / controllers
        self.drivingEncoder = self.drivingSparkFlex.getEncoder()
        self.turningEncoder = self.turningSparkMax.getAbsoluteEncoder()

        self.drivingPidController = self.drivingSparkFlex.getClosedLoopController()
        self.turningPidController = self.turningSparkMax.getClosedLoopController()

        self.drivingConfig.closedLoop.setFeedbackSensor(
            rev.FeedbackSensor.kPrimaryEncoder
        )
        self.turningConfig.closedLoop.setFeedbackSensor(
            rev.FeedbackSensor.kAbsoluteEncoder
        )

        # Drive encoder conversion factors
        self.drivingConfig.encoder.positionConversionFactor(
            ModuleConstants.kDrivingEncoderPositionFactor
        )
        self.drivingConfig.encoder.velocityConversionFactor(
            ModuleConstants.kDrivingEncoderVelocityFactor
        )

        # Turn encoder conversion factors
        self.turningConfig.absoluteEncoder.positionConversionFactor(
            ModuleConstants.kTurningEncoderPositionFactor
        )
        self.turningConfig.absoluteEncoder.velocityConversionFactor(
            ModuleConstants.kTurningEncoderVelocityFactor
        )

        # Invert turning encoder if needed
        self.turningConfig.absoluteEncoder.inverted(
            ModuleConstants.kTurningEncoderInverted
        )

        # PID wrap for turning
        self.turningConfig.closedLoop.positionWrappingEnabled(True)
        self.turningConfig.closedLoop.positionWrappingMinInput(
            ModuleConstants.kTurningEncoderPositionPIDMinInput
        )
        self.turningConfig.closedLoop.positionWrappingMaxInput(
            ModuleConstants.kTurningEncoderPositionPIDMaxInput
        )

        # Drive PID
        self.drivingConfig.closedLoop.P(ModuleConstants.kDrivingP)
        self.drivingConfig.closedLoop.I(ModuleConstants.kDrivingI)
        self.drivingConfig.closedLoop.D(ModuleConstants.kDrivingD)
        self.drivingConfig.closedLoop.velocityFF(ModuleConstants.kDrivingFF)
        self.drivingConfig.closedLoop.outputRange(
            ModuleConstants.kDrivingMinOutput,
            ModuleConstants.kDrivingMaxOutput,
        )

        # Turn PID
        self.turningConfig.closedLoop.P(ModuleConstants.kTurningP)
        self.turningConfig.closedLoop.I(ModuleConstants.kTurningI)
        self.turningConfig.closedLoop.D(ModuleConstants.kTurningD)
        self.turningConfig.closedLoop.velocityFF(ModuleConstants.kTurningFF)
        self.turningConfig.closedLoop.outputRange(
            ModuleConstants.kTurningMinOutput,
            ModuleConstants.kTurningMaxOutput,
        )

        self.drivingConfig.setIdleMode(ModuleConstants.kDrivingMotorIdleMode)
        self.turningConfig.setIdleMode(ModuleConstants.kTurningMotorIdleMode)

        # Apply configs
        self.drivingSparkFlex.configure(
            self.drivingConfig,
            ResetMode.kResetSafeParameters,
            PersistMode.kPersistParameters,
        )
        self.turningSparkMax.configure(
            self.turningConfig,
            ResetMode.kResetSafeParameters,
            PersistMode.kPersistParameters,
        )

        self.chassisAngularOffset = chassisAngularOffset
        self.desiredState.angle = Rotation2d(self.turningEncoder.getPosition())
        self.drivingEncoder.setPosition(0)

    def getState(self) -> SwerveModuleState:
        return SwerveModuleState(
            self.drivingEncoder.getVelocity(),
            Rotation2d(self.turningEncoder.getPosition() - self.chassisAngularOffset),
        )

    def getPosition(self) -> SwerveModulePosition:
        return SwerveModulePosition(
            self.drivingEncoder.getPosition(),
            Rotation2d(self.turningEncoder.getPosition() - self.chassisAngularOffset),
        )

    def setDesiredState(self, desiredState: SwerveModuleState) -> None:
        correctedDesiredState = SwerveModuleState()
        correctedDesiredState.speed = desiredState.speed
        correctedDesiredState.angle = desiredState.angle + Rotation2d(
            self.chassisAngularOffset
        )

        correctedDesiredState.optimize(
            Rotation2d(self.turningEncoder.getPosition())
        )

        self.drivingPidController.setReference(
            correctedDesiredState.speed,
            rev.SparkBase.ControlType.kVelocity,
        )
        self.turningPidController.setReference(
            correctedDesiredState.angle.radians(),
            rev.SparkBase.ControlType.kPosition,
        )

        self.desiredState = desiredState

    def resetEncoders(self) -> None:
        self.drivingEncoder.setPosition(0)