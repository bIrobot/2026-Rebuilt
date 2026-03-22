import rev
import commands2
from constants import DriveConstants

class Turn(commands2.Subsystem):
    def __init__(self):
        super().__init__()
        self.setName("Turn")
	

        self.Turret = rev.SparkMax(
            DriveConstants.Turretturn, rev.SparkLowLevel.MotorType.kBrushless
        )

        self.TurretEncoder = self.Turret.getEncoder()
        self.TurretMaxPos =.1
        self.TurretMinPos =-.3

    def Turret(self,speed):
        TurretPosition = self.TurretEncoder.getPosition()

        if speed > 0 and TurretPosition >= self.TurretMaxPos:
            self.Turret.set(0)
        elif speed < 0 and TurretPosition <= self.TurretMinPos:
            self.Turret.set(0)
        else:
            self.Turret.set(speed)
