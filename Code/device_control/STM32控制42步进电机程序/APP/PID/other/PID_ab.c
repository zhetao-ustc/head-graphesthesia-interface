#include "PID_ab.h"
ab_PID_P_struct PIDp[NumOfSeg][3];
ab_PID_S_struct PIDs[NumOfSeg][3];

void ab_PID_init(float Kp_p, float Ki_p, float Kd_p, float Kp_s, float Ki_s, float Kd_s)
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
			
			PIDs[i][j].deltaHallValue_Actual = 0;
			PIDs[i][j].deltaHallValue_Set = 0;
			PIDs[i][j].Err0 = 0;
			PIDs[i][j].Err1 = 0;
			PIDs[i][j].Integral = 0;
			PIDs[i][j].ab_PIDs_output = 0;
			PIDs[i][j].Kp = Kp_s;
			PIDs[i][j].Ki = Ki_s;
			PIDs[i][j].Kd = Kd_s;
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
			
			PIDs[i][j].deltaHallValue_Actual = HallValueDifference[i][j];			
			
			if(Received_data[9*i+3*j+2] == 1)
			{
				PIDp[i][j].HallValue_Set = Received_data[7*i+2*j];	
				PIDp[i][j].Err0 = PIDp[i][j].HallValue_Set - PIDp[i][j].HallValue_Actual;
				PIDp[i][j].Integral += PIDp[i][j].Err0;				
				PIDp[i][j].ab_PIDp_output = PIDp[i][j].Kp * PIDp[i][j].Err0 + PIDp[i][j].Ki * PIDp[i][j].Integral + PIDp[i][j].Kd * (PIDp[i][j].Err0 - PIDp[i][j].Err1);				
				PIDp[i][j].Err1 = PIDp[i][j].Err0;

				if(PIDp[i][j].ab_PIDp_output < Received_data[7*i+2*j+1])
				{
					PIDs[i][j].deltaHallValue_Set = PIDp[i][j].ab_PIDp_output;					
				}
				else
				{
					PIDs[i][j].deltaHallValue_Set = Received_data[7*i+2*j+1];
				}		
				PIDs[i][j].Err0 = PIDs[i][j].deltaHallValue_Set - PIDs[i][j].deltaHallValue_Actual;
				PIDs[i][j].Integral += PIDs[i][j].Err0;
				PIDs[i][j].ab_PIDs_output = -(PIDs[i][j].Kp * PIDs[i][j].Err0 + PIDs[i][j].Ki * PIDs[i][j].Integral + PIDs[i][j].Kd * (PIDs[i][j].Err0 - PIDs[i][j].Err1));				
				PIDs[i][j].Err1 = PIDs[i][j].Err0;

				if(PIDs[i][j].ab_PIDs_output <= 0)
				{
					PIDs[i][j].ab_PIDs_output = 0;
				}
				else if(PIDs[i][j].ab_PIDs_output >= 4095)
				{
					PIDs[i][j].ab_PIDs_output = 4095;
				}
			}

		}
	}	
}
