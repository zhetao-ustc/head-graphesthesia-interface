#include "PIDab.h"
ab_PID_P_struct PIDp[NumOfSeg][3];
ab_PID_S_struct PIDs[NumOfSeg][3];

void ab_PID_init(float Kp_p, float Ki_p, float Kd_p)
{
	u8 i,j = 0;
	for(i = 0;i < NumOfSeg;i++)
	{
		for(j = 0;j < 3;j++)
		{
			PIDp[i][j].HallValue_Actual = 0;
			PIDp[i][j].HallValue_Set = 0;
			PIDp[i][j].Err0 = 0;
			PIDp[i][j].Err1 = 0;
			PIDp[i][j].Integral = 0;
			PIDp[i][j].ab_PIDp_output = 0;
			PIDp[i][j].Kp = Kp_p;
			PIDp[i][j].Ki = Ki_p;
			PIDp[i][j].Kd = Kd_p;
			
		}
	}
}


void ab_PID_realize(void)
{
	u8 i,j = 0;
	for(i = 0;i < NumOfSeg;i++)
	{
		for(j = 0;j < 3;j++)
		{
			PIDp[i][j].HallValue_Actual = AdcDataSum[i][j]/N;		
			
			if(Received_data[6*i+2*j+1] == 0x01)
			{
				PIDp[i][j].HallValue_Set = Received_data[6*i+2*j];				
				PIDp[i][j].Err0 = -(PIDp[i][j].HallValue_Set - PIDp[i][j].HallValue_Actual);
				PIDp[i][j].Integral += PIDp[i][j].Err0;				
				PIDp[i][j].ab_PIDp_output = PIDp[i][j].Kp * PIDp[i][j].Err0 + PIDp[i][j].Ki * PIDp[i][j].Integral + PIDp[i][j].Kd * (PIDp[i][j].Err0 - PIDp[i][j].Err1);				
				PIDp[i][j].Err1 = PIDp[i][j].Err0;				
				
				if(PIDp[i][j].ab_PIDp_output <= 0)
				{
					PIDp[i][j].ab_PIDp_output = 0;
					setPWM(PCA9685_Addr_1, 3*i+j, 0);
				}
				else if(PIDp[i][j].ab_PIDp_output >= 4095)
				{
					PIDp[i][j].ab_PIDp_output = 4095;
					setPWM(PCA9685_Addr_1, 3*i+j, PIDp[i][j].ab_PIDp_output);
				}
				else
				{
					setPWM(PCA9685_Addr_1, 3*i+j, PIDp[i][j].ab_PIDp_output);
				}			
			}
			else
			{
				setPWM(PCA9685_Addr_1, 3*i+j, 0);
			}
		}
	}	
}


