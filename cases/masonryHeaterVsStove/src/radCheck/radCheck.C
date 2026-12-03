#include "fvCFD.H"
#include "radiationModel.H"
#include <fstream>
int main(int argc,char *argv[]){
 #include "setRootCase.H"
 #include "createTime.H"
 #include "createMesh.H"
 volScalarField T(IOobject("T",runTime.timeName(),mesh,IOobject::MUST_READ,IOobject::NO_WRITE),mesh);
 autoPtr<radiation::radiationModel> rad(radiation::radiationModel::New(T));
 scalarList prev(mesh.boundary().size(),GREAT);bool done=false;
 for(label iter=0;iter<60;iter++){
 rad->calculate();const auto& qr=mesh.lookupObject<volScalarField>("qr");
 scalarList powers(mesh.boundary().size(),0);scalar err=0,heater=1,total=0,maxqr=0;
 forAll(powers,b){if(mesh.boundary()[b].coupled())continue;powers[b]=gSum(qr.boundaryField()[b]*mesh.magSf().boundaryField()[b]);if(mesh.boundary()[b].name()=="heater")heater=mag(powers[b]);total+=powers[b];if(qr.boundaryField()[b].size())maxqr=max(maxqr,gMax(mag(qr.boundaryField()[b])));err=max(err,mag(powers[b]-prev[b]));}
 Info<<"RAD88 iteration "<<iter+1<<" heater "<<heater<<" error "<<err<<" closure "<<total<<" maxqr "<<maxqr<<endl;
 prev=powers;
 if(iter>0&&err<max(scalar(1e-8),.002*heater)){done=true;break;}
 }
 const auto& qr=mesh.lookupObject<volScalarField>("qr");
 Info<<"RAD88 converged "<<done<<endl;
 forAll(mesh.boundary(),b){if(mesh.boundary()[b].coupled())continue;Info<<"RAD88 patch "<<mesh.boundary()[b].name()<<" power "<<gSum(qr.boundaryField()[b]*mesh.magSf().boundaryField()[b])<<endl;}
 runTime.writeNow();
 Info<<"End"<<endl;return done?0:2;
}
